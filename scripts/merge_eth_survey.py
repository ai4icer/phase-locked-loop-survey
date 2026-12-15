#!/usr/bin/env python3
"""Merge ETH-EECIS PLL-Survey (MIT, Davami & Jang) into unified DB.
New titles appended; existing titles get empty fields filled. Attribution kept."""
import csv, math, re, sqlite3
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def norm(t):
    t = re.sub(r"^\s*\d+\.\d+\s+", "", str(t))
    return re.sub(r"[^a-z0-9]", "", t.lower())
def num(v):
    try: return float(str(v).strip()) if str(v).strip() not in ("", "-") else None
    except ValueError: return None

uni = ROOT/"data/processed/pll_vco_unified.csv"
rows = list(csv.DictReader(open(uni, encoding="utf-8")))
fields = list(rows[0].keys())
by_title = {norm(r["title"]): r for r in rows}
eth = list(csv.DictReader(open(ROOT/"data/external/eth-eecis-pll-survey/Papers/pll_data.csv",
                               encoding="utf-8-sig")))
added = filled = skipped = 0
for e in eth:
    title = (e.get("Name") or "").strip()
    if not title or e.get("Proceedings") == "Ours":
        skipped += 1; continue
    m = re.match(r"(.+?)'(\d{2})", e.get("Proceedings") or "")
    venue = m.group(1).strip() if m else (e.get("Proceedings") or "")
    venue = {"ESSERC": "ESSCIRC", "ASSCC": "A-SSCC"}.get(venue, venue)
    year = 2000 + int(m.group(2)) if m else ""
    vals = {
        "power_mw": num(e.get("Power")), "jitter_fs": num(e.get("Jitter")),
        "frac_spur_dbc": num(e.get("FracSpur")), "area_mm2": num(e.get("Area")),
        "process_nm": num(e.get("Tech")), "f_ref_mhz": num(e.get("Fref")),
        "f_center_ghz": num(e.get("Fout")), "fom_reported_db": num(e.get("FOM")),
    }
    exist = by_title.get(norm(title))
    if exist is not None:
        changed = False
        for k, v in vals.items():
            if v is not None and exist.get(k) in ("", None):
                exist[k] = v; changed = True
        if changed:
            p, j = num(exist.get("power_mw")), num(exist.get("jitter_fs"))
            if p and j:
                exist["fom_jp_db"] = round(10*math.log10(p*(j*1e-15)**2), 2)
            exist["sources"] = (exist["sources"] + ";ETH-EECIS::" + (e.get("URL") or ""))[:2000]
            filled += 1
        continue
    r = {f: "" for f in fields}
    r.update(topic="PLL", venue=venue, year=year, title=title,
             authors=(e.get("Authors") or "")[:300],
             arch_technique=", ".join(x for x in [e.get("Architecture"), e.get("PhaseDetector")] if x),
             oscillator=e.get("Oscillator") or "",
             int_frac="Fractional-N" if vals["frac_spur_dbc"] is not None else "",
             venues_all=venue, n_sources=1,
             sources="ETH-EECIS-PLL-Survey::" + (e.get("URL") or ""),
             quality_flag="eth_eecis_survey_mit",
             notes=f"FOM_N={e.get('FOM_N','')}; N={e.get('N','')}")
    for k, v in vals.items():
        r[k] = v if v is not None else ""
    tr = num(e.get("TuningRange"))
    if tr and vals["f_center_ghz"]:
        r["f_min_ghz"] = round(vals["f_center_ghz"] - tr/2, 4)
        r["f_max_ghz"] = round(vals["f_center_ghz"] + tr/2, 4)
        r["tuning_range_pct"] = round(100*tr/vals["f_center_ghz"], 2)
    p, j = vals["power_mw"], vals["jitter_fs"]
    r["fom_jp_db"] = round(10*math.log10(p*(j*1e-15)**2), 2) if p and j else ""
    rows.append(r); by_title[norm(title)] = r; added += 1

rows.sort(key=lambda r: (r["topic"], int(r["year"] or 0), r["title"]))
with open(uni, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
db = ROOT/"data/processed/pll_survey_unified.sqlite"
if db.exists(): db.unlink()
con = sqlite3.connect(db)
con.execute(f"CREATE TABLE designs ({','.join(chr(34)+c+chr(34) for c in fields)})")
con.executemany(f"INSERT INTO designs VALUES ({','.join('?'*len(fields))})",
                [[r[c] if r[c] != "" else None for c in fields] for r in rows])
con.commit(); con.close()
pll = [r for r in rows if r["topic"] == "PLL"]
print(f"ETH rows {len(eth)}: added {added}, existing filled {filled}, skipped {skipped}")
print(f"total {len(rows)}, PLL {len(pll)}, 2020+ {sum(1 for r in pll if int(r['year'] or 0)>=2020)}, "
      f"2023+ {sum(1 for r in pll if int(r['year'] or 0)>=2023)}")
