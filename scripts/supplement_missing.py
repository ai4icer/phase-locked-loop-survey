#!/usr/bin/env python3
"""Supplement missing data points from verifiable in-record sources:
title-embedded metrics (strict patterns, flagged title_sourced) and
field derivations (tuning-range midpoint, flagged derived_midpoint).
Run after apply_corrections.py. Idempotent; never overwrites existing
values. Abstract/full-text supplementation is not possible in bulk:
IEEE abstracts are elided in Crossref/Semantic Scholar."""
import csv, math, re, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT/"data/processed/pll_vco_unified.csv"
rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
fields = list(rows[0].keys())
gains = {}

def flag(r, f):
    cur = [x for x in r["quality_flag"].split(";") if x]
    if f not in cur: cur.append(f)
    r["quality_flag"] = ";".join(cur)

def gain(k): gains[k] = gains.get(k, 0) + 1

for r in rows:
    if r["topic"] != "PLL": continue
    t = r["title"]
    if not r["jitter_fs"]:
        m = re.search(r"(\d+(?:\.\d+)?)\s*-?\s*(fs|ps)(?:rms|RMS)?\b(?!\s*/)", t)
        # require jitter context nearby to avoid resolution mentions
        if m and re.search(r"jitter", t[max(0, m.start()-30):m.end()+30], re.I):
            v = float(m.group(1)) * (1000 if m.group(2).lower() == "ps" else 1)
            if 5 < v < 1e6:
                r["jitter_fs"] = f"{v:g}"; flag(r, "jitter_title_sourced"); gain("jitter_fs")
    if not r["power_mw"]:
        m = re.search(r"(\d+(?:\.\d+)?)\s*-?\s*(mW|µW|uW)\b(?!/GHz)", t)
        if m:
            v = float(m.group(1)) / (1000 if m.group(2) in ("µW", "uW") else 1)
            if 0.001 < v < 5000:
                r["power_mw"] = f"{v:g}"; flag(r, "power_title_sourced"); gain("power_mw")
    if not r["process_nm"]:
        m = re.search(r"\b(\d{2,3})\s*-?\s*nm\b", t)
        if m and 7 <= int(m.group(1)) <= 350:
            r["process_nm"] = m.group(1); flag(r, "process_title_sourced"); gain("process_nm")
    if not r["area_mm2"]:
        m = re.search(r"(\d+(?:\.\d+)?)\s*mm(?:2|²|\^2)", t)
        if m and 0.001 < float(m.group(1)) < 100:
            r["area_mm2"] = m.group(1); flag(r, "area_title_sourced"); gain("area_mm2")
    if not r["ref_spur_dbc"]:
        m = re.search(r"(-\d+(?:\.\d+)?)\s*dBc[^.]{0,20}reference spur", t, re.I) or \
            re.search(r"reference spur[^.]{0,20}(-\d+(?:\.\d+)?)\s*dBc", t, re.I)
        if m and -130 < float(m.group(1)) < -10:
            r["ref_spur_dbc"] = m.group(1); flag(r, "ref_spur_title_sourced"); gain("ref_spur_dbc")
    if not r["f_center_ghz"] and r["f_min_ghz"] and r["f_max_ghz"]:
        try:
            lo, hi = float(r["f_min_ghz"]), float(r["f_max_ghz"])
            if 0 < lo < hi:
                r["f_center_ghz"] = f"{(lo+hi)/2:.3f}"
                flag(r, "f_center_derived_midpoint"); gain("f_center_ghz")
        except ValueError:
            pass
    # recompute FoM if now possible and absent
    if not r["fom_jp_db"] and r["power_mw"] and r["jitter_fs"]:
        try:
            p, j = float(r["power_mw"]), float(r["jitter_fs"])
            r["fom_jp_db"] = f"{10*math.log10(p*(j*1e-15)**2):.2f}"; gain("fom_jp_db")
        except ValueError:
            pass

with open(CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
db = ROOT/"data/processed/pll_survey_unified.sqlite"
if db.exists():
    con = sqlite3.connect(db)
    for (tb,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        cols = [x[1] for x in con.execute(f"PRAGMA table_info({tb})")]
        if "title" in cols and "quality_flag" in cols:
            for r in rows:
                sets = ", ".join(f"{c}=?" for c in cols if c in fields)
                con.execute(f"UPDATE {tb} SET {sets} WHERE title=?",
                            [r[c] for c in cols if c in fields] + [r["title"]])
    con.commit(); con.close()
print("gains:", gains)
pll = [r for r in rows if r["topic"] == "PLL"]
for k in ("power_mw", "jitter_fs", "f_center_ghz", "ref_spur_dbc", "area_mm2", "process_nm"):
    n = sum(1 for r in pll if r[k])
    print(k, f"{n}/{len(pll)} ({100*n/len(pll):.0f}%)")
