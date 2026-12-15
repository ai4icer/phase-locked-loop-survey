#!/usr/bin/env python3
"""Merge all PLL/VCO survey Excels -> deduplicated unified database.
Dedup key: normalized title (strip session prefix/punct/case).
Field priority: detailed ISSCC schema > ISCAS/TCAS/TMTT schema > generic schema.
Conflicts recorded, never silently overwritten. VCO tagged topic=VCO.
"""
import csv, json, math, re, sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT/"data/processed"; FIG = ROOT/"figures"
OUT.mkdir(parents=True, exist_ok=True); FIG.mkdir(exist_ok=True)

FILES = [ROOT/"data/raw/PLL___ISSCC2010_2022.xlsx",
         ROOT/"data/raw/PLL_TCAS-I_ISCAS_TMTT.xlsx"] + \
        sorted((ROOT/"data/raw/batch2").glob("*.xlsx"))

VENUE_MAP = {"ISSCC low power": "ISSCC", "ASSC": "A-SSCC", "VLSIC": "VLSI",
             "TCSII": "TCAS-II", "RFIC\u4f1a\u8bae": "RFIC", "DAC\u4f1a\u8bae": "DAC",
             "ICCAD\u4f1a\u8bae": "ICCAD", "TCAD\u671f\u520a": "TCAD", "Sheet1": "ISSCC",
             "Sheet2": "ISSCC", "ISSCC2010_2022": "ISSCC",
             "ISSCC(2010-2022)": "ISSCC", "ISSCC(2000-2009)": "ISSCC"}

def norm_title(t):
    t = re.sub(r"^\s*\d+\.\d+\s+", "", str(t))          # session prefix 32.1
    return re.sub(r"[^a-z0-9]", "", t.lower())

def clean(v):
    if v in (None, "", "X"): return ""
    return str(v).strip()

def first_num(v):
    if v in (None, "", "X"): return None
    if isinstance(v, (int, float)): return float(v)
    m = re.search(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", str(v).replace(",", ""))
    return float(m.group()) if m else None

def parse_jitter_fs(raw, header):
    """Return (fs, integration_band). Generic sheets: fs + band text.
    Detailed ISSCC/ISCAS/TCAS: ps. TMTT: fs."""
    if raw in (None, "", "X"): return None, ""
    s = str(raw)
    band = ""
    m = re.search(r"(\d+(?:\.\d+)?\s*[kKmM]?)\s*(?:--|-|~|to)\s*(\d+(?:\.\d+)?\s*[kKmM])", s)
    if m and ("M" in m.group(2) or "k" in m.group(1)):
        band = f"{m.group(1).strip()}-{m.group(2).strip()}"
    v = first_num(s)
    if v is None or v <= 0: return None, band
    h = header.lower()
    if "ps" in h: v *= 1000
    elif "fs" in h: pass
    elif v < 10: v *= 1000        # generic small values are ps
    return round(v, 2), band

def parse_tuning(raw):
    if raw in (None, "", "X"): return None, None
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(raw))]
    nums = [n/1000 if n > 200 else n for n in nums]      # MHz -> GHz guard
    if len(nums) >= 2 and nums[1] > nums[0]: return nums[0], nums[1]
    return None, None

HEADER_MAP = [
    ("year", r"^year|year of publication"), ("authors", r"^authors?|authors \(\u4e00\u4f5c\)"),
    ("institution", r"^\u673a\u6784|affiliation"), ("title", r"^title$"),
    ("venue_col", r"^publication$|publication media"),
    ("arch_class", r"\u6a21\u62df/\u6570\u5b57|architecture1"), ("arch_type", r"\u67b6\u6784 type|architecture2"),
    ("arch_technique", r"\u5177\u4f53\u6280\u672f|architecture3|^architecture$|^archetecture$"),
    ("oscillator", r"\u632f\u8361\u5668"), ("int_frac", r"\u6574\u6570/\u5206\u6570"),
    ("f_ref_mhz", r"^fref|^ref\(mhz\)|ref frequency"),
    ("f_test_ghz", r"\u6d4b\u8bd5fre"), ("f_center_raw", r"central"),
    ("f_min_ghz", r"fmin"), ("f_max_ghz", r"fmax"),
    ("tuning_raw", r"tuning range|tunning range|tunning rang"),
    ("power_raw", r"^power|^p_dc"), ("vdd_raw", r"^vdd|supply"),
    ("jitter_raw", r"jitter"), ("pn_raw", r"phase noise|^pn"),
    ("pn_1mhz_raw", r"pn@1mhz\(dbc\)$"),
    ("frac_spur_raw", r"frac spur"), ("ref_spur_raw", r"^ref spur"),
    ("spur_raw", r"^spur$"),
    ("process_raw", r"\u5de5\u827a|technology|^tech|technology node"),
    ("area_raw", r"^area|chip area"), ("fom_raw", r"^fom"),
    ("notes", r"^point$|comments"), ("application", r"^application$"),
]
def map_headers(head):
    m = {}
    for j, h in enumerate(head):
        hl = clean(h).lower().replace("\n", " ")
        if not hl or "\u5f52\u4e00\u5316" in hl or "\u8ba1\u7b97" in hl: continue
        for field, pat in HEADER_MAP:
            if field not in m and re.search(pat, hl):
                m[field] = (j, clean(h)); break
    return m

records, skipped = [], []
for path in FILES:
    wb = load_workbook(path, read_only=True, data_only=True)
    for ws in wb.worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows: continue
        hrow = next((i for i, r in enumerate(rows[:5])
                     if any(clean(v).lower() == "title" for v in r)), None)
        biblio = False
        if hrow is None:
            # JSSC/TCAS-I bibliography sheets: year-group rows, title col D, arch col N
            if any(len(r) > 3 and r[3] and len(str(r[3])) > 30 for r in rows[:5]):
                hrow, biblio = -1, True
            else:
                skipped.append(f"{path.name}::{ws.title}"); continue
        head = rows[hrow] if hrow >= 0 else []
        hm = map_headers(head) if hrow >= 0 else {}
        if not biblio and "title" not in hm:
            skipped.append(f"{path.name}::{ws.title}"); continue
        detailed = len(head) >= 24
        priority = 3 if detailed else (2 if "Tech[nm]" in [clean(h) for h in head] else 1)
        topic = "VCO" if "VCO" in path.name else "PLL"
        venue = VENUE_MAP.get(ws.title.strip(), ws.title.strip())
        year_ff = None
        for ri, r in enumerate(rows[hrow+1:], start=hrow+2):
            def get(field):
                if biblio:
                    return {  # col: A idx, B authors, D title, N arch
                        "authors": r[1] if len(r) > 1 else None,
                        "title": r[3] if len(r) > 3 else None,
                        "arch_technique": r[13] if len(r) > 13 else None,
                    }.get(field)
                jh = hm.get(field)
                return r[jh[0]] if jh and len(r) > jh[0] else None
            # year forward-fill (grouped sheets)
            yv = get("year") if not biblio else (r[0] if r and r[0] else None)
            ym = re.search(r"(19|20)\d{2}", str(yv)) if yv else None
            if ym: year_ff = int(ym.group())
            title = clean(get("title"))
            if len(title) < 15: continue
            if title.lower().startswith(("\u6bcf\u884c", "\u8865\u4e0a")): continue
            jhead = hm.get("jitter_raw", (0, ""))[1]
            jitter_fs, band = parse_jitter_fs(get("jitter_raw"), jhead)
            fmin, fmax = first_num(get("f_min_ghz")), first_num(get("f_max_ghz"))
            if fmin is None:
                fmin, fmax = parse_tuning(get("tuning_raw"))
            fcen = first_num(get("f_center_raw"))
            if fcen and fcen > 200: fcen = round(fcen/1000, 4)
            power = first_num(get("power_raw"))
            notes = clean(get("notes"))
            extra_notes = ""
            if len(r) > 29 and r[29]: extra_notes = clean(r[29])  # file1 AD col
            rec = {
                "topic": topic, "venue": clean(get("venue_col")) or venue,
                "year": year_ff, "authors": clean(get("authors")),
                "institution": clean(get("institution")), "title": title,
                "arch_class": clean(get("arch_class")), "arch_type": clean(get("arch_type")),
                "arch_technique": clean(get("arch_technique")),
                "oscillator": clean(get("oscillator")), "int_frac": clean(get("int_frac")),
                "f_ref_mhz": first_num(get("f_ref_mhz")), "f_test_ghz": first_num(get("f_test_ghz")),
                "f_center_ghz": fcen, "f_min_ghz": fmin, "f_max_ghz": fmax,
                "power_mw": power, "vdd_v": first_num(get("vdd_raw")),
                "jitter_fs": jitter_fs, "jitter_integration": band,
                "pn_raw": clean(get("pn_raw")), "pn_1mhz_dbc_hz": first_num(get("pn_1mhz_raw")),
                "frac_spur_dbc": first_num(get("frac_spur_raw")),
                "ref_spur_dbc": first_num(get("ref_spur_raw")) or first_num(get("spur_raw")),
                "process_nm": first_num(get("process_raw")),
                "area_mm2": first_num(get("area_raw")),
                "fom_reported_db": (lambda v: v if v is not None and -320 < v < -80 else None)(
                    first_num(get("fom_raw"))),
                "simulated": "Y" if "simulat" in (notes+extra_notes).lower() else "",
                "notes": (notes + " " + extra_notes).strip(),
                "_priority": priority, "_src": f"{path.name}::{ws.title}::r{ri}",
            }
            if topic == "VCO" and fcen is None:
                fosc = first_num(r[6]) if len(r) > 6 else None
                rec["f_center_ghz"] = round(fosc/1e9, 4) if fosc else None
            records.append(rec)

# CSV duplicate of ISSCC detailed
csv_path = ROOT/"data/raw/batch2/ISSCC_2010-2022.csv"
with open(csv_path, encoding="utf-8-sig") as f:
    for ri, r in enumerate(csv.reader(f)):
        if ri == 0 or len(r) < 7 or len(r[6]) < 15: continue
        records.append({"topic": "PLL", "venue": "ISSCC", "year": first_num(r[2]),
                        "title": r[6].strip(), "_priority": 0,
                        "_src": f"ISSCC_2010-2022.csv::r{ri+1}"})

# --- merge by normalized title
groups = defaultdict(list)
for rec in records: groups[norm_title(rec["title"])].append(rec)
FIELDS = ["topic","venue","year","authors","institution","title","arch_class","arch_type",
          "arch_technique","oscillator","int_frac","f_ref_mhz","f_test_ghz","f_center_ghz",
          "f_min_ghz","f_max_ghz","tuning_range_pct","power_mw","vdd_v","jitter_fs",
          "jitter_integration","fom_jp_db","pn_raw","pn_1mhz_dbc_hz","frac_spur_dbc",
          "ref_spur_dbc","process_nm","area_mm2","fom_reported_db","simulated","notes",
          "quality_flag","venues_all","n_sources","sources"]
merged, conflicts = [], []
for key, grp in groups.items():
    grp.sort(key=lambda r: -r["_priority"])
    out = {}
    for field in FIELDS:
        if field in ("tuning_range_pct","fom_jp_db","n_sources","sources"): continue
        vals = [(r["_priority"], r.get(field)) for r in grp
                if r.get(field) not in (None, "")]
        if not vals: out[field] = None; continue
        out[field] = vals[0][1]
        if field in ("power_mw","jitter_fs","process_nm","area_mm2","year"):
            distinct = {round(float(v), 3) for _, v in vals
                        if isinstance(v, (int, float))}
            if len(distinct) > 1 and max(distinct) > 0 and \
               (max(distinct)-min(distinct))/max(distinct) > 0.02:
                conflicts.append({"title": out.get("title","")[:70], "field": field,
                                  "values": sorted(distinct)})
    out["title"] = max((r["title"] for r in grp), key=len)
    out["year"] = int(out["year"]) if out.get("year") else None
    fmin, fmax, fcen = out.get("f_min_ghz"), out.get("f_max_ghz"), out.get("f_center_ghz")
    out["tuning_range_pct"] = round(100*(fmax-fmin)/fcen, 2) \
        if None not in (fmin, fmax, fcen) and fcen else None
    if out.get("power_mw") is not None and out["power_mw"] <= 0:
        out["power_mw"] = None
    p, j = out.get("power_mw"), out.get("jitter_fs")
    # unit correction: no integration band + implausible FoM => value was ps, not fs
    # (verified: TVLSI 2016 ADPLL rms jitter 26.8 ps in paper, entered as 26.8)
    unit_corrected = False
    if p and j and not out.get("jitter_integration") and \
            10*math.log10(p*(j*1e-15)**2) < -265:
        j = j*1000; out["jitter_fs"] = j; unit_corrected = True
    out["fom_jp_db"] = round(10*math.log10(p*(j*1e-15)**2), 2) if p and j else None
    out["_unit_corrected"] = unit_corrected
    flags = []
    if out.pop("_unit_corrected", False): flags.append("jitter_unit_corrected_ps_to_fs")
    if out.get("fom_jp_db") is not None and out["fom_jp_db"] < -265:
        flags.append("fom_suspect_check_units_or_sim")
    arch = (out.get("arch_technique") or "")
    if re.search(r"ADDLL|(?<!M)DLL", arch) and "PLL" not in arch.replace("ADDLL",""):
        flags.append("dll_not_pll")
    out["quality_flag"] = ";".join(flags)
    out["venues_all"] = ";".join(sorted({VENUE_MAP.get(r["_src"].split("::")[1].strip(),
                                  r["_src"].split("::")[1].strip())
                                  for r in grp if "::" in r["_src"]}))
    out["n_sources"] = len(grp)
    out["sources"] = "; ".join(sorted({r["_src"].rsplit("::r",1)[0] for r in grp}))
    merged.append(out)
merged.sort(key=lambda r: (r["topic"], r["year"] or 0, r["title"]))

with open(OUT/"pll_vco_unified.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader(); w.writerows(merged)
db = OUT/"pll_survey_unified.sqlite"
if db.exists(): db.unlink()
con = sqlite3.connect(db)
con.execute(f"CREATE TABLE designs ({','.join(chr(34)+c+chr(34) for c in FIELDS)})")
con.executemany(f"INSERT INTO designs VALUES ({','.join('?'*len(FIELDS))})",
                [[r[c] for c in FIELDS] for r in merged])
con.commit(); con.close()

pll = [r for r in merged if r["topic"] == "PLL"]
vco = [r for r in merged if r["topic"] == "VCO"]
stats = {
    "raw_titled_records": len(records), "unique_designs": len(merged),
    "pll": len(pll), "vco": len(vco), "duplicate_rows_merged": len(records)-len(merged),
    "skipped_sheets": skipped,
    "pll_by_venue": Counter(r["venue"] for r in pll).most_common(),
    "pll_year_range": [min(r["year"] for r in pll if r["year"]),
                       max(r["year"] for r in pll if r["year"])],
    "pll_fill_pct": {c: round(100*sum(1 for r in pll if r[c] not in (None,""))/len(pll),1)
                     for c in FIELDS if c not in ("sources","n_sources","title")},
    "conflicts": len(conflicts), "conflict_examples": conflicts[:15],
    "simulated_flagged": sum(1 for r in pll if r["simulated"] == "Y"),
    "with_jitter_band": sum(1 for r in pll if r["jitter_integration"]),
}
(ROOT/"docs/unified-stats.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: stats[k] for k in
      ("raw_titled_records","unique_designs","pll","vco","duplicate_rows_merged",
       "pll_year_range","conflicts","simulated_flagged","with_jitter_band")},
      ensure_ascii=False))
print("venues", stats["pll_by_venue"])
print("fill", {k: stats["pll_fill_pct"][k] for k in
      ("year","power_mw","jitter_fs","fom_jp_db","pn_raw","frac_spur_dbc",
       "ref_spur_dbc","process_nm","area_mm2","f_center_ghz")})
print("skipped", len(skipped), skipped[:8])

# --- figures
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .3, "figure.dpi": 200})
pts = [r for r in pll if r["power_mw"] and r["jitter_fs"] and r["simulated"] != "Y" and "fom_suspect" not in r["quality_flag"] and "dll_not_pll" not in r["quality_flag"]]
fig, ax = plt.subplots(figsize=(6.4, 4.8))
ax.scatter([r["power_mw"] for r in pts], [r["jitter_fs"] for r in pts], s=22, alpha=.55)
xs = np.logspace(-1, 2.6, 50)
for fomv in (-230, -240, -250):
    ax.plot(xs, 1e15*np.sqrt(10**(fomv/10)/xs), "--", lw=.9, color="gray")
    ax.text(xs[-1]*1.05, 1e15*np.sqrt(10**(fomv/10)/xs[-1]), f"FoM {fomv} dB",
            va="center", fontsize=8, color="gray")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.05, 900)
ax.set_xlabel("Power (mW)"); ax.set_ylabel("RMS jitter (fs)")
ax.set_title(f"PLL survey {stats['pll_year_range'][0]}-{stats['pll_year_range'][1]}: "
             f"power vs jitter (n={len(pts)}/{len(pll)}, simulated excluded)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG/"fig1_unified_power_jitter.png")
fig.savefig(FIG/"fig1_unified_power_jitter.pdf"); plt.close(fig)

venues = [(v, c) for v, c in stats["pll_by_venue"] if c >= 10]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.barh([v for v, _ in venues][::-1], [c for _, c in venues][::-1])
ax.set_xlabel("Unique designs in sample")
ax.set_title(f"PLL sample by venue (n={len(pll)} unique, deduplicated)", fontsize=9)
fig.tight_layout(); fig.savefig(FIG/"fig2_unified_venues.png")
fig.savefig(FIG/"fig2_unified_venues.pdf"); plt.close(fig)

key = ["f_ref_mhz","power_mw","vdd_v","jitter_fs","jitter_integration","pn_raw",
       "frac_spur_dbc","ref_spur_dbc","process_nm","area_mm2"]
labels = ["f_ref","Power","VDD","Jitter","Jitter band","PN (raw)","Frac spur",
          "Ref spur","Process","Area"]
vals = [stats["pll_fill_pct"][k] for k in key]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.barh(labels[::-1], vals[::-1]); ax.set_xlim(0, 100)
for i, v in enumerate(vals[::-1]): ax.text(v+1, i, f"{v:.0f}%", va="center", fontsize=8)
ax.set_xlabel(f"Reported (%) of n={len(pll)} PLL designs")
ax.set_title("Reporting completeness, unified PLL sample", fontsize=9)
fig.tight_layout(); fig.savefig(FIG/"fig3_unified_reporting.png")
fig.savefig(FIG/"fig3_unified_reporting.pdf"); plt.close(fig)
print("figures done pts", len(pts))
