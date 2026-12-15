#!/usr/bin/env python3
"""Category classification from title/technique keywords + trend figures."""
import csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent
rows = [r for r in csv.DictReader(open(ROOT/"data/processed/pll_vco_unified.csv", encoding="utf-8"))
        if r["topic"] == "PLL"]
def num(r, k):
    try: return float(r[k]) if r[k] not in ("", None) else None
    except ValueError: return None

CATS = [
    ("Cascaded", r"cascaded|dual-loop|two-stage|multi-loop"),
    ("Sub-sampling", r"sub-?sampling|sampling pll|sspll|spll"),
    ("Injection-locked", r"injection[- ]lock"),
    ("MDLL", r"\bmdll\b|multiplying delay"),
    ("Bang-bang", r"bang[- ]bang|bbpd|bbpll"),
    ("ADPLL/DPLL", r"adpll|all-digital|digital pll|dpll"),
    ("CPPLL/Analog", r"charge[- ]pump|cppll|analog pll"),
    ("Fractional-N (other)", r"fractional"),
]
def classify(r):
    t = (r["title"] + " " + r["arch_technique"]).lower()
    for name, pat in CATS:
        if re.search(pat, t): return name
    return "Other/Integer-N"
for r in rows: r["_cat"] = classify(r)
clean = [r for r in rows if r["simulated"] != "Y" and "dll_not_pll" not in r["quality_flag"]
         and "fom_suspect" not in r["quality_flag"]]
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .3})
def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(ROOT/f"figures/{name}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)
stats = {"categories": Counter(r["_cat"] for r in rows)}

# Fig6 category share by era
eras = [(2003,2009),(2010,2014),(2015,2019),(2020,2026)]
cats = [c for c,_ in CATS] + ["Other/Integer-N"]
fig, ax = plt.subplots(figsize=(6.4,4.4)); bottom=[0]*4
for c in cats:
    vals=[]
    for lo,hi in eras:
        tot=sum(1 for r in rows if lo<=int(r["year"])<=hi)
        vals.append(100*sum(1 for r in rows if r["_cat"]==c and lo<=int(r["year"])<=hi)/max(tot,1))
    ax.bar([f"{lo}-{hi}" for lo,hi in eras], vals, bottom=bottom, label=c)
    bottom=[b+v for b,v in zip(bottom,vals)]
ax.set_ylabel("Share of corpus (%)"); ax.legend(fontsize=7, ncol=2)
ax.set_title("Architecture mix by era (keyword-classified, n=1197)")
save(fig,"fig6_arch_era")

# Fig7 FoM by category (box-ish: median + best)
fig, ax = plt.subplots(figsize=(6.4,4.4))
data=[]
for c in cats:
    v=[num(r,"fom_jp_db") for r in clean if r["_cat"]==c and num(r,"fom_jp_db")]
    if len(v)>=8: data.append((c,v))
ax.boxplot([v for _,v in data], labels=[f"{c}\nn={len(v)}" for c,v in data],
           showfliers=False)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=7)
ax.set_ylabel("FoM_JP (dB)"); ax.set_title("Jitter-power FoM by architecture category")
save(fig,"fig7_fom_category")
stats["cat_fom"]={c:{"n":len(v),"median":round(statistics.median(v),1),"best":round(min(v),1)} for c,v in data}

# Fig8 process / fout / fref / area medians by year
fig, axes = plt.subplots(2,2,figsize=(6.4,5.2))
for ax,(field,label,log) in zip(axes.flat,[("process_nm","Process (nm)",False),
        ("f_center_ghz","Output freq (GHz)",True),("f_ref_mhz","Reference (MHz)",True),
        ("area_mm2","Area (mm2)",True)]):
    by=defaultdict(list)
    for r in clean:
        v=num(r,field)
        if v: by[int(r["year"])].append(v)
    yrs=sorted(y for y in by if len(by[y])>=5)
    ax.plot(yrs,[statistics.median(by[y]) for y in yrs],"o-",ms=3)
    if log: ax.set_yscale("log")
    ax.set_title(label,fontsize=9); ax.set_xlabel("Year")
fig.suptitle("Median design parameters by year")
fig.tight_layout(); save(fig,"fig8_params_year")

# Fig9 jitter frontier by era: best jitter per year + median
by=defaultdict(list)
for r in clean:
    v=num(r,"jitter_fs")
    if v: by[int(r["year"])].append(v)
yrs=sorted(y for y in by if len(by[y])>=5)
fig,ax=plt.subplots(figsize=(6.4,4.4))
ax.plot(yrs,[min(by[y]) for y in yrs],"o-",label="best jitter")
ax.plot(yrs,[statistics.median(by[y]) for y in yrs],"s-",label="median jitter")
ax.set_yscale("log"); ax.set_ylabel("RMS jitter (fs)"); ax.set_xlabel("Year"); ax.legend()
ax.set_title("Jitter frontier vs typical design")
save(fig,"fig9_jitter_year")
stats["jitter_year"]={str(y):[round(min(by[y]),1),round(statistics.median(by[y]),1)] for y in yrs if y>=2015}

# Fig10 spur trends
fig,ax=plt.subplots(figsize=(6.4,4.4))
for field,label in [("frac_spur_dbc","Fractional spur"),("ref_spur_dbc","Reference spur")]:
    by=defaultdict(list)
    for r in clean:
        v=num(r,field)
        if v is not None: by[int(r["year"])].append(v)
    yrs=sorted(y for y in by if len(by[y])>=4)
    ax.plot(yrs,[statistics.median(by[y]) for y in yrs],"o-",ms=3,label=label+" median")
    ax.plot(yrs,[min(by[y]) for y in yrs],"--",lw=.8,label=label+" best")
ax.set_ylabel("Spur (dBc)"); ax.set_xlabel("Year"); ax.legend(fontsize=7)
ax.set_title("Spur levels over time (reported subset only)")
save(fig,"fig10_spur_year")

# Fig11 LC vs ring share + FoM
def osc(r):
    t=(r["oscillator"]+" "+r["title"]).lower()
    if "ring" in t or r["oscillator"]=="RO": return "Ring"
    if "lc" in t: return "LC"
    return None
fig,axes=plt.subplots(1,2,figsize=(6.4,4.0))
for ax in axes: ax.grid(alpha=.3)
vals=[]
for lo,hi in eras:
    sub=[r for r in rows if lo<=int(r["year"])<=hi and osc(r)]
    vals.append(100*sum(1 for r in sub if osc(r)=="Ring")/max(len(sub),1))
axes[0].bar([f"{lo}-{hi}" for lo,hi in eras],vals,color="#d95f02")
axes[0].set_ylabel("Ring share of LC/ring-known (%)"); axes[0].set_title("Ring oscillator adoption")
for o,c in [("LC","#3a6ea5"),("Ring","#d95f02")]:
    v=[num(r,"fom_jp_db") for r in clean if osc(r)==o and num(r,"fom_jp_db")]
    axes[1].hist(v,bins=24,alpha=.6,label=f"{o} n={len(v)}",color=c)
axes[1].set_xlabel("FoM_JP (dB)"); axes[1].legend(); axes[1].set_title("FoM: LC vs ring")
fig.tight_layout(); save(fig,"fig11_oscillator")
stats["osc"]={o:{"n_fom":len([r for r in clean if osc(r)==o and num(r,'fom_jp_db')]),
                 "median_fom":round(statistics.median([num(r,'fom_jp_db') for r in clean if osc(r)==o and num(r,'fom_jp_db')]),1)} for o in ("LC","Ring")}
(ROOT/"docs/paper-stats2.json").write_text(json.dumps(stats,indent=1,default=dict))
print(json.dumps(stats,indent=1,default=dict))
