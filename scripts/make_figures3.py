#!/usr/bin/env python3
import csv, json, re, statistics
from collections import Counter, defaultdict
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent
rows = [r for r in csv.DictReader(open(ROOT/"data/processed/pll_vco_unified.csv", encoding="utf-8"))
        if r["topic"] == "PLL"]
def num(r,k):
    try: return float(r[k]) if r[k] not in ("",None) else None
    except ValueError: return None
CATS=[("Cascaded",r"cascaded|dual-loop|two-stage|multi-loop"),
("Sub-sampling",r"sub-?sampling|sampling pll|sspll|spll"),
("Injection-locked",r"injection[- ]lock"),("MDLL",r"\bmdll\b|multiplying delay"),
("Bang-bang",r"bang[- ]bang|bbpd|bbpll"),("ADPLL/DPLL",r"adpll|all-digital|digital pll|dpll"),
("CPPLL/Analog",r"charge[- ]pump|cppll|analog pll"),("Fractional-N (other)",r"fractional")]
def classify(r):
    t=(r["title"]+" "+r["arch_technique"]).lower()
    for n,p in CATS:
        if re.search(p,t): return n
    return "Other/Integer-N"
for r in rows: r["_cat"]=classify(r)
clean=[r for r in rows if r["simulated"]!="Y" and "dll_not_pll" not in r["quality_flag"]
       and "fom_suspect" not in r["quality_flag"]]
plt.rcParams.update({"font.size":9,"axes.grid":True,"grid.alpha":.3})
def save(fig,name):
    for ext in ("png","pdf"): fig.savefig(ROOT/f"figures/{name}.{ext}",dpi=220,bbox_inches="tight")
    plt.close(fig)
eras=[(2003,2009),(2010,2014),(2015,2019),(2020,2026)]
# Fig12 category median FoM by era
fig,ax=plt.subplots(figsize=(6.4,4.4))
for c,_ in CATS:
    xs,ys=[],[]
    for lo,hi in eras:
        v=[num(r,"fom_jp_db") for r in clean if r["_cat"]==c and lo<=int(r["year"])<=hi and num(r,"fom_jp_db")]
        if len(v)>=5: xs.append((lo+hi)/2); ys.append(statistics.median(v))
    if len(xs)>=2: ax.plot(xs,ys,"o-",ms=4,label=c)
ax.set_ylabel("Median FoM_JP (dB)"); ax.set_xlabel("Era"); ax.legend(fontsize=7,ncol=2)
ax.set_title("Median FoM trajectory by architecture family")
save(fig,"fig12_cat_fom_era")
# Fig13 power & jitter medians by category
cats=[c for c,_ in CATS]+["Other/Integer-N"]
fig,axes=plt.subplots(1,2,figsize=(6.4,4.2))
for ax,(field,label) in zip(axes,[("power_mw","Median power (mW)"),("jitter_fs","Median jitter (fs)")]):
    vals=[];names=[]
    for c in cats:
        v=[num(r,field) for r in clean if r["_cat"]==c and num(r,field)]
        if len(v)>=8: names.append(c); vals.append(statistics.median(v))
    ax.barh(names[::-1],vals[::-1],color="#3a6ea5"); ax.set_xscale("log"); ax.set_xlabel(label)
    ax.tick_params(labelsize=7)
fig.tight_layout(); save(fig,"fig13_cat_power_jitter")
# Fig14 tuning range vs jitter
pts=[(num(r,"tuning_range_pct"),num(r,"jitter_fs")) for r in clean
     if num(r,"tuning_range_pct") and num(r,"jitter_fs")]
fig,ax=plt.subplots(figsize=(6.4,4.4))
ax.scatter([p[0] for p in pts],[p[1] for p in pts],s=14,alpha=.6,color="#3a6ea5")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Tuning range (%)")
ax.set_ylabel("RMS jitter (fs)"); ax.set_title(f"Tuning range vs jitter (n={len(pts)})")
save(fig,"fig14_tuning_jitter")
# Fig15 area vs process
pts=[(num(r,"process_nm"),num(r,"area_mm2")) for r in clean
     if num(r,"process_nm") and num(r,"area_mm2")]
fig,ax=plt.subplots(figsize=(6.4,4.4))
ax.scatter([p[0] for p in pts],[p[1] for p in pts],s=14,alpha=.6,color="#d95f02")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Process node (nm)")
ax.set_ylabel("Area (mm2)"); ax.set_title(f"Area vs process node (n={len(pts)})")
save(fig,"fig15_area_process")
# Fig16 publications per year by venue group
fig,ax=plt.subplots(figsize=(6.4,4.4))
groups={"ISSCC/JSSC":["ISSCC","JSSC"],"VLSI/CICC/RFIC":["VLSI","CICC","RFIC"],
        "ESSCIRC/A-SSCC":["ESSCIRC","A-SSCC"],"Journals (TCAS/TMTT/TVLSI)":["TCAS-I","TCAS-II","TMTT","TVLSI"],
        "ISCAS/DAC":["ISCAS","DAC"]}
yrs=list(range(2003,2027)); bottom=[0]*len(yrs)
for g,vs in groups.items():
    vals=[sum(1 for r in rows if int(r["year"])==y and r["venue"] in vs) for y in yrs]
    ax.bar(yrs,vals,bottom=bottom,label=g); bottom=[b+v for b,v in zip(bottom,vals)]
ax.set_ylabel("Designs in corpus"); ax.set_xlabel("Year"); ax.legend(fontsize=7)
ax.set_title("Corpus coverage by year and venue group (collection scope, not field output)")
save(fig,"fig16_year_venue")
stats={}
best=sorted([r for r in clean if num(r,"fom_jp_db")],key=lambda r:num(r,"fom_jp_db"))[:15]
stats["top15"]=[{k:r[k] for k in ("fom_jp_db","year","venue","power_mw","jitter_fs","f_center_ghz","title","_cat")} for r in best]
for lo,hi in eras:
    sub=[r for r in clean if lo<=int(r["year"])<=hi]
    fom=[num(r,"fom_jp_db") for r in sub if num(r,"fom_jp_db")]
    stats[f"era_{lo}_{hi}"]={"n":len(sub),"median_fom":round(statistics.median(fom),1) if fom else None,
      "best_fom":round(min(fom),1) if fom else None,
      "median_jitter":round(statistics.median([num(r,'jitter_fs') for r in sub if num(r,'jitter_fs')]),1),
      "median_power":round(statistics.median([num(r,'power_mw') for r in sub if num(r,'power_mw')]),2)}
(ROOT/"docs/paper-stats3.json").write_text(json.dumps(stats,indent=1))
print(json.dumps(stats,indent=1)[:2500])
