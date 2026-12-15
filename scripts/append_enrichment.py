#!/usr/bin/env python3
"""Append web-enrichment records (2023+) to unified DB with title dedup."""
import csv, math, re, sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def norm(t):
    t = re.sub(r"^\s*\d+\.\d+\s+", "", str(t))
    return re.sub(r"[^a-z0-9]", "", t.lower())
def num(v):
    try: return float(v) if v not in ("", None) else None
    except ValueError: return None

uni_path = ROOT/"data/processed/pll_vco_unified.csv"
rows = list(csv.DictReader(open(uni_path, encoding="utf-8")))
fields = list(rows[0].keys())
seen = {norm(r["title"]) for r in rows}
added = 0
for e in csv.DictReader(open(ROOT/"data/enrichment_2023plus.csv", encoding="utf-8")):
    if norm(e["title"]) in seen:
        print("dup skip", e["title"][:60]); continue
    r = {f: "" for f in fields}
    for k in ("topic","venue","authors","institution","title","arch_technique",
              "int_frac","jitter_integration","notes"):
        if k in r: r[k] = e.get(k, "")
    r["year"] = e["year"]
    for k in ("f_ref_mhz","f_min_ghz","f_max_ghz","f_center_ghz","power_mw","vdd_v",
              "jitter_fs","frac_spur_dbc","ref_spur_dbc","process_nm","area_mm2",
              "fom_reported_db"):
        v = num(e.get(k)); r[k] = v if v is not None else ""
    p, j = num(e["power_mw"]), num(e["jitter_fs"])
    r["fom_jp_db"] = round(10*math.log10(p*(j*1e-15)**2), 2) if p and j else ""
    fmin, fmax, fcen = num(e["f_min_ghz"]), num(e["f_max_ghz"]), num(e["f_center_ghz"])
    if fcen is None and fmin and fmax: fcen = (fmin+fmax)/2; r["f_center_ghz"] = fcen
    r["tuning_range_pct"] = round(100*(fmax-fmin)/fcen, 2) if fmin and fmax and fcen else ""
    r["venues_all"] = e["venue"]; r["n_sources"] = 1
    r["sources"] = "web-enrichment::" + e["source_url"]
    r["quality_flag"] = "web_enriched_abstract_level"
    rows.append(r); seen.add(norm(e["title"])); added += 1

rows.sort(key=lambda r: (r["topic"], int(r["year"] or 0), r["title"]))
with open(uni_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
db = ROOT/"data/processed/pll_survey_unified.sqlite"
if db.exists(): db.unlink()
con = sqlite3.connect(db)
con.execute(f"CREATE TABLE designs ({','.join(chr(34)+c+chr(34) for c in fields)})")
con.executemany(f"INSERT INTO designs VALUES ({','.join('?'*len(fields))})",
                [[r[c] if r[c] != "" else None for c in fields] for r in rows])
con.commit(); con.close()
pll = [r for r in rows if r["topic"] == "PLL"]
print(f"added {added}, total {len(rows)}, PLL {len(pll)}, "
      f"years {min(int(r['year']) for r in pll)}-{max(int(r['year']) for r in pll)}, "
      f"2023+ {sum(1 for r in pll if int(r['year'])>=2023)}")
