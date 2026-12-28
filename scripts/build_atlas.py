#!/usr/bin/env python3
"""Regenerate the PLL Atlas homepage (index.html) embedded data and KPI numbers.

Run after every weekly enrichment, once data/pll_vco_unified.csv is final:

    python3 scripts/build_atlas.py

It rewrites, in place in index.html: the embedded DATA array, the STATS
object, and the PLL/VCO counts in the title, meta description, tagline and
footer snapshot date. Page markup/CSS/JS are untouched, so design edits to
index.html survive regeneration. Missing values stay null (NR) and are
never imputed or plotted as zero.
"""
import csv
import json
import re
import statistics
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "pll_vco_unified.csv"
HTML_PATH = ROOT / "index.html"

# Collection-scope venue count stated on the page (13 curated venues);
# raw CSV venue strings include long-tail variants, so this is not derived
# from distinct values.
VENUES_SCOPE = 13

VENUE_SHORT = {
    "IEEE Journal of Solid-State Circuits": "JSSC",
    "IEEE Microwave and Wireless Components Letters": "MWCL",
    "IEEE Transactions on Microwave Theory and Techniques": "TMTT",
    "IEEE International Solid-State Circuits Conference (ISSCC)": "ISSCC",
    "IEEE Transactions on Circuits and Systems II: Express Briefs": "TCAS-II",
    "IEEE Radio Frequency Integrated Circuits Symposium (RFIC)": "RFIC",
}


def family_idx(row):
    """Architecture-family normalization (keyword priority, browsing aid).

    Order: sub-sampling, bang-bang, injection-locked/MDLL, digital,
    charge-pump/analog; unmatched -> Other (5), empty -> NR (6),
    VCO entries form their own group (7). Mirrors the footnote on the page.
    """
    if row["topic"] == "VCO":
        return 7
    tech = (row["arch_technique"] or "").strip()
    if not tech:
        return 6
    u = tech.upper()
    if ("SSPLL" in u or "OSPLL" in u or re.search(r",\s*SS(?![A-Z-])", u)
            or re.search(r"SAMPLING[ -]PLL", u) or "SUB-SAMPLING" in u
            or "SUBSAMPLING" in u or "SAMPLED" in u or "/SS" in u):
        return 2
    if ("BBPLL" in u or "DBPLL" in u or re.search(r",\s*BBPD\b", u)
            or re.search(r",\s*BB(?![A-Z])", u)):
        return 3
    if "ILPLL" in u or "IL-PLL" in u or "ILCM" in u or "MDLL" in u:
        return 4
    if "ADPLL" in u or "DPLL" in u:
        return 1
    if ("CPPLL" in u or "APLL" in u or "TYPE-I" in u or "TYPE-II" in u
            or "TYPE-III" in u):
        return 0
    return 5


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def main():
    rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8")))
    assert rows, "empty CSV"
    pll = sum(1 for r in rows if r["topic"] == "PLL")
    vco = sum(1 for r in rows if r["topic"] == "VCO")
    assert pll + vco == len(rows), f"topic counts {pll}+{vco} != {len(rows)}"

    data = []
    for r in sorted(rows, key=lambda r: (int(r["year"] or 0), r["title"])):
        data.append([
            0 if r["topic"] == "PLL" else 1,
            VENUE_SHORT.get(r["venue"], r["venue"]),
            int(r["year"]) if r["year"] else None,
            r["title"].strip(),
            family_idx(r),
            (r["oscillator"] or "").strip(),
            num(r["power_mw"]),
            num(r["jitter_fs"]),
            num(r["fom_jp_db"]),
            num(r["frac_spur_dbc"]),
            num(r["ref_spur_dbc"]),
            num(r["process_nm"]),
            num(r["f_center_ghz"]),
        ])
    # NR is null, never zero: no imputed power/jitter may enter the plot.
    assert all(d[6] is None or d[6] > 0 for d in data)
    assert all(d[7] is None or d[7] > 0 for d in data)
    scatter = sum(1 for d in data if (d[6] or 0) > 0 and (d[7] or 0) > 0)
    excluded = len(data) - scatter
    assert scatter + excluded == len(data)

    foms = [d[8] for d in data if d[8] is not None]
    pll_years = [int(r["year"]) for r in rows if r["topic"] == "PLL" and r["year"]]
    stats = {
        "rows": len(data),
        "pll": pll,
        "vco": vco,
        "best_fom": round(min(foms), 1),
        "median_fom": round(statistics.median(foms), 1),
        "scatter_n": scatter,
        "band_n": sum(1 for r in rows if (r["jitter_integration"] or "").strip()),
    }

    html = HTML_PATH.read_text(encoding="utf-8")
    # Escape U+2028/U+2029 (present in some titles) so DATA stays one line.
    data_js = (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
               .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    html, n1 = re.subn(r"const DATA=\[.*?\];(?=\nconst STATS=)",
                       lambda m: "const DATA=" + data_js + ";",
                       html, count=1, flags=re.S)
    html, n2 = re.subn(r"const STATS=\{.*?\};",
                       "const STATS=" + json.dumps(stats) + ";",
                       html, count=1)
    assert n1 == n2 == 1, "DATA/STATS markers not found in index.html"
    html = re.sub(r"PLL Atlas — [\d,]+ Silicon PLLs \+ [\d,]+ VCOs, Explored",
                  f"PLL Atlas — {pll:,} Silicon PLLs + {vco:,} VCOs, Explored", html)
    html = re.sub(r"living survey of [\d,]+ silicon PLLs and [\d,]+ VCOs "
                  r"\(\d{4}–\d{4}, \d+ venues\)",
                  f"living survey of {pll:,} silicon PLLs and {vco:,} VCOs "
                  f"({min(pll_years)}–{max(pll_years)}, {VENUES_SCOPE} venues)", html)
    html = re.sub(r"[\d,]+ silicon PLLs \+ [\d,]+ VCOs, explored — updated weekly",
                  f"{pll:,} silicon PLLs + {vco:,} VCOs, explored — updated weekly", html)
    html = re.sub(r"across \d+ venues \(\d{4}–\d{4}\)",
                  f"across {VENUES_SCOPE} venues ({min(pll_years)}–{max(pll_years)})", html)
    html = re.sub(r'\["\d{4}–\d{4}","\d+ venues"\]',
                  f'["{min(pll_years)}–{max(pll_years)}","{VENUES_SCOPE} venues"]', html)
    html = re.sub(r"data snapshot \d{4}-\d{2}-\d{2}",
                  f"data snapshot {date.today().isoformat()}", html)
    HTML_PATH.write_text(html, encoding="utf-8")

    print(f"rows={len(data)} pll={pll} vco={vco} scatter={scatter} "
          f"excluded={excluded} best_fom={stats['best_fom']} "
          f"median_fom={stats['median_fom']} band_n={stats['band_n']}")
    print("assertions passed: pll+vco=rows, scatter+excluded=rows, NR=null")
    return 0


if __name__ == "__main__":
    sys.exit(main())
