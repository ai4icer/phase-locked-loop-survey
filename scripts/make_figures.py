#!/usr/bin/env python3
"""Paper figures from unified DB (PLL only, simulated/DLL/suspect excluded)."""
import csv, json
from collections import Counter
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
clean = [r for r in rows if r["simulated"] != "Y"
         and "dll_not_pll" not in r["quality_flag"]
         and "fom_suspect" not in r["quality_flag"]]
stats = {"n_pll": len(rows), "n_clean": len(clean)}
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": .3})

def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(ROOT/f"figures/{name}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)

# Fig1 power-jitter
pts = [(num(r,"power_mw"), num(r,"jitter_fs"), int(r["year"])) for r in clean
       if num(r,"power_mw") and num(r,"jitter_fs")]
fig, ax = plt.subplots(figsize=(6.2,4.4))
for lo,hi,c in [(2003,2012,"#8aa8c8"),(2013,2019,"#3a6ea5"),(2020,2026,"#d95f02")]:
    s=[p for p in pts if lo<=p[2]<=hi]
    ax.scatter([p[0] for p in s],[p[1] for p in s],s=14,alpha=.65,color=c,label=f"{lo}-{hi} (n={len(s)})")
for fom in (-240,-250,-260):
    xs=[0.01,100]; ax.plot(xs,[10**((fom-10*__import__('math').log10(x))/20)*1e15 for x in xs],
                           "--",lw=.8,color="gray")
    ax.annotate(f"FoM {fom} dB",(xs[1],10**((fom-10)/20)*1e15),fontsize=7,color="gray")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Power (mW)")
ax.set_ylabel("RMS jitter (fs)"); ax.legend(framealpha=.9)
ax.set_title(f"PLL power vs jitter, 2003-2026 (n={len(pts)}/{len(rows)}; sim/DLL excluded)")
save(fig,"fig1_power_jitter"); stats["fig1_n"]=len(pts)

# Fig2 jitter vs frac spur
pts2=[(num(r,"frac_spur_dbc"),num(r,"jitter_fs")) for r in clean
      if num(r,"frac_spur_dbc") is not None and num(r,"jitter_fs")]
fig,ax=plt.subplots(figsize=(6.2,4.4))
ax.scatter([p[0] for p in pts2],[p[1] for p in pts2],s=14,alpha=.65,color="#3a6ea5")
ax.set_yscale("log"); ax.set_xlabel("Fractional spur (dBc)"); ax.set_ylabel("RMS jitter (fs)")
ax.set_title(f"Jitter vs fractional spur (n={len(pts2)}; only {100*len(pts2)/len(rows):.0f}% report both)")
save(fig,"fig2_jitter_spur"); stats["fig2_n"]=len(pts2)

# Fig3 FoM by year (best per year + median)
import statistics
by={}
for r in clean:
    f=num(r,"fom_jp_db")
    if f: by.setdefault(int(r["year"]),[]).append(f)
yrs=sorted(y for y in by if len(by[y])>=3)
fig,ax=plt.subplots(figsize=(6.2,4.4))
ax.plot(yrs,[min(by[y]) for y in yrs],"o-",label="best FoM_JP")
ax.plot(yrs,[statistics.median(by[y]) for y in yrs],"s-",label="median")
ax.set_xlabel("Year"); ax.set_ylabel("FoM_JP (dB)"); ax.legend()
ax.set_title("Jitter-power FoM evolution (unified recomputation)")
save(fig,"fig3_fom_year"); stats["fom_by_year"]={str(y):[round(min(by[y]),1),round(statistics.median(by[y]),1),len(by[y])] for y in yrs}

# Fig4 reporting completeness
fields=[("power_mw","Power"),("process_nm","Process"),("jitter_fs","Jitter"),
        ("area_mm2","Area"),("f_center_ghz","f_out"),("ref_spur_dbc","Ref spur"),
        ("frac_spur_dbc","Frac spur"),("jitter_integration","Jitter int. band")]
rates=[100*sum(1 for r in rows if r[k] not in ("",None))/len(rows) for k,_ in fields]
fig,ax=plt.subplots(figsize=(6.2,3.8))
ax.barh([n for _,n in fields][::-1],rates[::-1],color="#3a6ea5")
for i,v in enumerate(rates[::-1]): ax.text(v+1,i,f"{v:.0f}%",va="center",fontsize=8)
ax.set_xlim(0,105); ax.set_xlabel(f"Reporting rate (% of {len(rows)} PLLs)")
ax.set_title("What PLL papers report - and what they omit")
save(fig,"fig4_reporting"); stats["reporting"]={n:round(v,1) for (_,n),v in zip(fields,rates)}

# Fig5 venue distribution
vc=Counter(r["venue"] for r in rows).most_common(13)
fig,ax=plt.subplots(figsize=(6.2,3.8))
ax.barh([v for v,_ in vc][::-1],[c for _,c in vc][::-1],color="#3a6ea5")
ax.set_xlabel("Designs"); ax.set_title(f"Corpus by venue (n={len(rows)}, 2003-2026)")
save(fig,"fig5_venues"); stats["venues"]=dict(vc)
best=sorted([r for r in clean if num(r,"fom_jp_db")],key=lambda r:num(r,"fom_jp_db"))[:8]
stats["best_fom"]=[{k:r[k] for k in ("fom_jp_db","year","venue","power_mw","jitter_fs","title")} for r in best]
(ROOT/"docs/paper-stats.json").write_text(json.dumps(stats,indent=1,ensure_ascii=False))
print(json.dumps(stats,indent=1,ensure_ascii=False)[:1800])
