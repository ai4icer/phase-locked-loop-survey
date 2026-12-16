#!/usr/bin/env python3
"""Apply verified metric corrections after the merge pipeline.
Run order: build_unified -> append_enrichment -> merge_eth_survey ->
apply_corrections. Each rule cites its evidence; see
docs/verification-report.md. Idempotent."""
import csv, math, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT/"data/processed/pll_vco_unified.csv"
rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
fields = list(rows[0].keys())

def flag(r, f):
    cur = [x for x in r["quality_flag"].split(";") if x]
    if f not in cur: cur.append(f)
    r["quality_flag"] = ";".join(cur)

def refom(r):
    try:
        p, j = float(r["power_mw"]), float(r["jitter_fs"])
        r["fom_jp_db"] = f"{10*math.log10(p*(j*1e-15)**2):.2f}"
    except (ValueError, TypeError):
        r["fom_jp_db"] = ""

applied = []
for r in rows:
    t = r["title"].lower()
    if "21-ghz fractional-n synthesizer" in t and r["ref_spur_dbc"] == "35.0":
        r["ref_spur_dbc"] = "-35.0"; flag(r, "spur_sign_corrected"); applied.append(t[:50])
    if "22.06mw" in t and r["power_mw"] == "2.06":
        r["power_mw"] = "22.06"; flag(r, "power_title_corrected"); refom(r); applied.append(t[:50])
    if "307mhz output pll" in t and r["jitter_fs"] == "190.5":
        r["jitter_fs"] = "190500"; flag(r, "jitter_unit_corrected_ps_to_fs"); refom(r); applied.append(t[:50])
    if "sub-100" in t and "crystal-less rf transmitter" in t and r["power_mw"] == "96.0":
        r["power_mw"] = "0.096"; flag(r, "power_unit_corrected_uw_to_mw")
        flag(r, "power_scope_tx_total"); refom(r); applied.append(t[:50])
    if "530 ps integrated jitter" in t and r["jitter_fs"] == "470.0":
        # Title says 530 ps; stored 470 (fs) is a suspect unit slip and does
        # not match the title value, so blank jitter/FoM rather than guess.
        r["jitter_fs"] = ""; r["fom_jp_db"] = ""
        flag(r, "jitter_suspect_unit_slip_excluded"); applied.append(t[:50])
    if "ulv-ss-pll" in t and r["jitter_fs"] == "156.7":
        flag(r, "headline_point_differs")
    if "135fsrms-jitter" in t and r["jitter_fs"] == "89.0":
        flag(r, "headline_point_differs")


# Duplicate merge: ISSCC 2023 ULV-SS-PLL appears twice (ETH-EECIS row with
# "O.4V" title typo at a different operating point, web-enriched headline
# row). Keep the headline row, fold in process/area, note the
# alternate operating point, drop the duplicate.
eth = [r for r in rows if "ulv-ss-pll" in r["title"].lower() and "o.4v" in r["title"].lower()]
web = [r for r in rows if "ulv-ss-pll" in r["title"].lower() and "0.4v" in r["title"].lower()]
if eth and web:
    e, w = eth[0], web[0]
    for k in ("process_nm", "area_mm2"):
        if not w[k] and e[k]: w[k] = e[k]
    note = "Alt operating point (ETH-EECIS): 156.7 fs at 1.03 mW; FOM_N=-272; N=40"
    if note not in w["notes"]:
        w["notes"] = (w["notes"] + "; " + note).strip("; ")
    flag(w, "merged_duplicate")
    rows.remove(e)
    applied.append("merged duplicate ULV-SS-PLL")

with open(CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

db = ROOT/"data/processed/pll_survey_unified.sqlite"
if db.exists():
    con = sqlite3.connect(db)
    tables = [x[0] for x in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    for tb in tables:
        cols = [x[1] for x in con.execute(f"PRAGMA table_info({tb})")]
        if "title" in cols and "quality_flag" in cols:
            for r in rows:
                sets = ", ".join(f"{c}=?" for c in cols if c in fields)
                con.execute(f"UPDATE {tb} SET {sets} WHERE title=?",
                            [r[c] for c in cols if c in fields] + [r["title"]])
            # Delete ghost rows removed from the CSV (e.g. merged
            # duplicates); UPDATE alone never removes them.
            titles = [r["title"] for r in rows]
            marks = ",".join("?" * len(titles))
            cur = con.execute(
                f"DELETE FROM {tb} WHERE title NOT IN ({marks})", titles)
            if cur.rowcount:
                applied.append(f"deleted {cur.rowcount} ghost sqlite row(s)")
    con.commit(); con.close()
print(f"applied {len(applied)} corrections")
for a in applied: print(" ", a)
