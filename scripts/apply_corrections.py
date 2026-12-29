#!/usr/bin/env python3
"""Apply verified metric corrections after the merge pipeline.
Run order: build_unified -> append_enrichment -> merge_eth_survey ->
apply_corrections. Each rule cites its evidence; see
docs/verification-report.md. Idempotent."""
import csv, math, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT/"data/pll_vco_unified.csv"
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
    # Tao et al. CSS integer-N JSSC 2026: ETH row stored 17.7-22.3 GHz;
    # abstract (JSSC 61(2):475-490) states 18.8-23.3 GHz prototype range.
    if t == "a pll technique: charge-steering sampling" and r["f_min_ghz"] == "17.7":
        r["f_min_ghz"] = "18.8"; r["f_max_ghz"] = "23.3"
        r["f_center_ghz"] = "21.05"; r["tuning_range_pct"] = "21.38"
        flag(r, "freq_range_corrected_abstract"); applied.append(t[:50])
    if t == "a pll technique: charge-steering sampling":
        note = "Lock 0.61 us for 200 MHz initial error (FLL 0.27 + ADPLL 0.34); loop power 1.3 mW of 9.95 mW total"
        if note not in r["notes"]:
            r["notes"] = (r["notes"] + "; " + note).strip("; ")
            applied.append("css integer lock note")
    # Tao et al. CSS fractional-N JSSC 2025: headline row is fractional mode;
    # record the integer-mode operating point from the USTC/CAS release.
    if t == "a charge-domain fractional-n adpll based on charge-steering sampling":
        note = "Alt integer-N mode: 96 fs, -60 dBc ref spur (USTC/CAS release); fractional headline 167.8 fs, worst in-band frac spur -47.8 dBc"
        if note not in r["notes"]:
            r["notes"] = (r["notes"] + "; " + note).strip("; ")
            applied.append("css fractional alt-mode note")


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

# Deduplicate exact normalized title duplicates (same venue & year)
import re
from collections import defaultdict

def _norm_t(t):
    t = re.sub(r"^\s*\d+\.\d+\s+", "", str(t))
    t = t.replace("μ", "u").replace("µ", "u").replace("−", "-")
    return re.sub(r"[^a-z0-9]", "", t.lower())

def _score(r):
    # Prefer populated core metrics and ETH/source-rich rows
    core = ["power_mw", "jitter_fs", "area_mm2", "oscillator", "int_frac", "f_center_ghz", "f_ref_mhz", "frac_spur_dbc", "ref_spur_dbc", "process_nm", "pn_raw"]
    s = sum(1 for k in core if (r.get(k) or "").strip())
    if "[ETH-type:" in (r.get("notes") or ""):
        s += 3
    return (s, len(r.get("notes") or ""))

groups = defaultdict(list)
for r in rows:
    if r["topic"] == "PLL":
        groups[(_norm_t(r["title"]), r["venue"], str(r["year"]))].append(r)

to_remove = set()
for key, grp in groups.items():
    if len(grp) <= 1:
        continue
    grp_sorted = sorted(grp, key=_score, reverse=True)
    keep = grp_sorted[0]
    for dup in grp_sorted[1:]:
        for k in fields:
            if k in ("title", "topic", "venue", "year", "quality_flag", "venues_all", "notes", "n_sources"):
                continue
            if not (keep.get(k) or "").strip() and (dup.get(k) or "").strip():
                keep[k] = dup[k]
        # Merge notes
        for part in (dup.get("notes") or "").split(";"):
            p = part.strip()
            if p and p not in (keep.get("notes") or ""):
                keep["notes"] = ((keep.get("notes") or "") + "; " + p).strip("; ")
        # Merge venues_all
        vs = [x.strip() for x in (keep.get("venues_all") or "").split(";") if x.strip()]
        for v in (dup.get("venues_all") or "").split(";"):
            v = v.strip()
            if v and v not in vs:
                vs.append(v)
        keep["venues_all"] = ";".join(vs)
        flag(keep, "merged_duplicate")
        to_remove.add(id(dup))
        applied.append(f"dedup {keep['venue']} {keep['year']}: {keep['title'][:45]}")
if to_remove:
    rows = [r for r in rows if id(r) not in to_remove]

# Apply web-verified 2020-2026 backfill CSV (idempotent, never overwrites populated values)
bf_path = ROOT / "data/verified_backfill_2020_2026.csv"
if bf_path.exists():
    for b in csv.DictReader(open(bf_path, encoding="utf-8")):
        sub = b["title_substr"].lower()
        fld = b["field"].strip()
        val = b["value"].strip()
        if not fld or not val or fld not in fields:
            continue
        for r in rows:
            if (r["venue"] == b["venue"].strip()
                    and str(r["year"]) == b["year"].strip()
                    and sub in r["title"].lower()):
                if not (r.get(fld) or "").strip():
                    r[fld] = val
                    note_txt = (b.get("note") or "").strip()
                    if note_txt and note_txt not in (r.get("notes") or ""):
                        r["notes"] = ((r.get("notes") or "") + "; " + note_txt).strip("; ")
                    flag(r, "web_verified")
                    if fld in ("power_mw", "jitter_fs"):
                        refom(r)
                    applied.append(f"backfill {r['venue']} {r['year']} {fld}={val}")
                break

with open(CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

db = ROOT/"data/pll_survey_unified.sqlite"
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
