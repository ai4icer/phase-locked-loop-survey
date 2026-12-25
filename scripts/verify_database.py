#!/usr/bin/env python3
"""Verify the PLL database.
Stage 1: strict CSV schema/shift check, internal consistency (FoM recompute,
ranges, signs), and exact row-count parity across CSV, SQLite, and XLSX.
Stage 2: bibliographic check of every title against Crossref (year/venue),
cached to docs/verify-cache.json. Skipped when --offline is passed."""
import argparse
import csv
import json
import math
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data/pll_vco_unified.csv"
DB_PATH = ROOT / "data/pll_survey_unified.sqlite"
XLSX_PATH = ROOT / "data/pll_survey_workbook.xlsx"


def num(r, k):
    try:
        return float(r[k]) if r[k] not in ("", None) else None
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="Skip Stage 2 Crossref network checks")
    args = ap.parse_args()

    # Schema & column-shift check
    with open(CSV_PATH, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        bad_cols = [(i, len(rec)) for i, rec in enumerate(reader) if len(rec) != len(header)]
    assert not bad_cols, f"CSV column-shift rows detected: {bad_cols[:5]}"

    all_rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    rows = [r for r in all_rows if r["topic"] == "PLL"]
    vco_rows = [r for r in all_rows if r["topic"] == "VCO"]

    # SQLite & XLSX row-count parity
    db_count = None
    if DB_PATH.exists():
        con = sqlite3.connect(DB_PATH)
        db_count = con.execute("SELECT COUNT(*) FROM designs").fetchone()[0]
        con.close()
        assert db_count == len(all_rows), f"SQLite count {db_count} != CSV count {len(all_rows)}"

    xlsx_pll = xlsx_vco = None
    if XLSX_PATH.exists():
        import openpyxl
        wb = openpyxl.load_workbook(XLSX_PATH, read_only=True)
        xlsx_pll = wb["PLL Publications"].max_row - 1
        xlsx_vco = wb["VCO Publications"].max_row - 1
        wb.close()
        assert xlsx_pll == len(rows), f"XLSX PLL count {xlsx_pll} != CSV PLL count {len(rows)}"
        assert xlsx_vco == len(vco_rows), f"XLSX VCO count {xlsx_vco} != CSV VCO count {len(vco_rows)}"

    issues = []
    for r in rows:
        qf = r.get("quality_flag") or ""
        if any(f in qf for f in ("fom_suspect", "non_pll_excluded", "excluded")):
            continue
        p, j, fom = num(r, "power_mw"), num(r, "jitter_fs"), num(r, "fom_jp_db")
        if p and j and fom:
            calc = 10 * math.log10(p * (j * 1e-15) ** 2)
            if abs(calc - fom) > 0.15:
                issues.append((r["title"][:60], f"FoM mismatch stored {fom} calc {calc:.2f}"))
        if p and not (0.0005 < p < 5000):
            issues.append((r["title"][:60], f"power outlier {p} mW"))
        if j and not (5 < j < 1e6):
            issues.append((r["title"][:60], f"jitter outlier {j} fs"))
        if fom and fom < -266:
            issues.append((r["title"][:60], f"FoM implausible {fom}"))
        for k in ("ref_spur_dbc", "frac_spur_dbc"):
            v = num(r, k)
            if v is not None and not (-130 < v < -10):
                issues.append((r["title"][:60], f"{k} outlier {v}"))
        y = int(r["year"])
        if not (1990 <= y <= 2026):
            issues.append((r["title"][:60], f"year {y}"))

    print(f"Parity OK: CSV={len(all_rows)} (PLL={len(rows)}, VCO={len(vco_rows)}), "
          f"SQLite={db_count}, XLSX=(PLL={xlsx_pll}, VCO={xlsx_vco})")
    print(f"CSV shifted rows: 0")
    print(f"Stage 1: {len(rows)} PLL rows checked, {len(issues)} internal issues")
    for t, m in issues[:20]:
        print(" ", t, "|", m)

    if args.offline:
        return

    # Stage 2 Crossref
    cache_path = ROOT / "docs/verify-cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}

    def norm(s):
        return re.sub(r"[^a-z0-9]", "", s.lower())

    VENUE_KEYS = {
        "ISSCC": "solid-state circuits conference", "JSSC": "solid-state circuits",
        "TCAS-I": "circuits and systems i", "TCAS-II": "circuits and systems ii",
        "TMTT": "microwave theory", "ISCAS": "circuits and systems",
        "CICC": "custom integrated circuits", "VLSI": "vlsi",
        "RFIC": "radio frequency integrated", "ESSCIRC": "solid-state circuits conference",
        "A-SSCC": "asian solid-state", "TVLSI": "very large scale", "DAC": "design automation",
    }
    todo = [r for r in rows if norm(r["title"]) not in cache]
    print(f"Stage 2: {len(todo)} titles to query, {len(cache)} cached", flush=True)

    def query(r):
        q = urllib.parse.quote(r["title"][:200])
        url = f"https://api.crossref.org/works?rows=1&select=title,container-title,published,DOI&query.title={q}"
        req = urllib.request.Request(url, headers={"User-Agent": "pll-survey-verify/1.0 (mailto:ai4icer@users.noreply.github.com)"})
        items = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=25) as resp:
                    items = json.load(resp)["message"]["items"]
                break
            except Exception:
                time.sleep(3 * (attempt + 1))
        if items is None:
            return norm(r["title"]), None
        for it in items:
            tt = (it.get("title") or [""])[0]
            a = set(re.findall(r"[a-z0-9]+", r["title"].lower()))
            b = set(re.findall(r"[a-z0-9]+", tt.lower()))
            if a and len(a & b) / len(a) >= 0.75:
                year = None
                try:
                    year = it["published"]["date-parts"][0][0]
                except Exception:
                    pass
                return norm(r["title"]), {
                    "found": True, "year": year,
                    "container": (it.get("container-title") or [""])[0],
                    "doi": it.get("DOI"),
                }
        return norm(r["title"]), {"found": False}

    with ThreadPoolExecutor(max_workers=6) as ex:
        for i, (k, v) in enumerate(ex.map(query, todo)):
            if v is not None:
                cache[k] = v
            if i % 100 == 99:
                cache_path.write_text(json.dumps(cache))
                print(f"  {i+1}/{len(todo)}", flush=True)
    cache_path.write_text(json.dumps(cache))

    found = year_ok = venue_ok = 0
    mismatch = []
    for r in rows:
        c = cache.get(norm(r["title"]))
        if not c or not c["found"]:
            continue
        found += 1
        if c["year"] and abs(c["year"] - int(r["year"])) <= 1:
            year_ok += 1
        else:
            mismatch.append((r["title"][:55], r["year"], c["year"], r["venue"], c["container"][:40]))
        key = VENUE_KEYS.get(r["venue"], "")
        if key and key in c["container"].lower():
            venue_ok += 1
    print(f"Crossref: found {found}/{len(rows)} ({100*found/len(rows):.1f}%), "
          f"year match (±1) {year_ok}, venue match {venue_ok}")
    print(f"Year mismatches: {len(mismatch)}")
    for m in mismatch[:25]:
        print(" ", m)
    (ROOT / "docs/verify-report.json").write_text(json.dumps(
        {"rows": len(rows), "internal_issues": issues, "crossref_found": found,
         "year_match": year_ok, "venue_match": venue_ok, "year_mismatches": mismatch}, indent=1))


if __name__ == "__main__":
    main()
