#!/usr/bin/env python3
"""Publication-quality redraw of all survey figures.
Style designed with Magpie main group (codex/gpt-6.3-astra), 2026-12-15.
Data are read from the unified CSV; nothing is hard-coded."""
import csv, re, statistics
from collections import Counter
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

ROOT = Path(__file__).resolve().parent.parent
COL = 3.40
C = {"blue": "#0072B2", "vermillion": "#D55E00", "green": "#009E73",
     "purple": "#CC79A7", "orange": "#E69F00", "sky": "#56B4E9",
     "indigo": "#332288", "wine": "#882255"}
INK, GRAY, LIGHT, GRID = "#222222", "#666666", "#B5B5B5", "#DDDDDD"
PALETTE = [C["blue"], C["vermillion"], C["green"], C["purple"], C["orange"],
           C["sky"], C["indigo"], C["wine"], "#7F7F7F"]
mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Libertinus Serif", "STIX Two Text", "Times New Roman",
                   "TeX Gyre Termes", "STIXGeneral", "DejaVu Serif"],
    "font.size": 8.0, "mathtext.fontset": "stix", "text.color": INK,
    "figure.dpi": 150, "savefig.dpi": 400,
    "figure.constrained_layout.use": True,
    "axes.prop_cycle": cycler(color=PALETTE),
    "axes.edgecolor": INK, "axes.linewidth": 0.7,
    "axes.labelsize": 8.5, "axes.labelcolor": INK, "axes.labelpad": 2.5,
    "axes.titlesize": 8.5, "axes.titlepad": 4,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.45,
    "grid.alpha": 1.0, "axes.axisbelow": True,
    "xtick.direction": "in", "ytick.direction": "in",
    "xtick.major.size": 3.2, "ytick.major.size": 3.2,
    "xtick.minor.size": 1.8, "ytick.minor.size": 1.8,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "xtick.color": INK, "ytick.color": INK,
    "legend.fontsize": 7.0, "legend.frameon": True,
    "legend.facecolor": "white", "legend.edgecolor": LIGHT,
    "legend.framealpha": 0.92, "legend.handlelength": 1.6,
    "lines.linewidth": 1.25, "lines.markersize": 3.6,
    "patch.linewidth": 0.6, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})

rows = [r for r in csv.DictReader(open(ROOT/"data/pll_vco_unified.csv", encoding="utf-8"))
        if r["topic"] == "PLL"]
def num(r, k):
    try: return float(r[k]) if r[k] not in ("", None) else None
    except ValueError: return None
CATS = [("Cascaded", r"cascaded|dual-loop|two-stage|multi-loop"),
        ("Sub-sampling", r"sub-?sampling|sampling pll|sspll|spll"),
        ("Injection-locked", r"injection[- ]lock"),
        ("MDLL", r"\bmdll\b|multiplying delay"),
        ("Bang-bang", r"bang[- ]bang|bbpd|bbpll"),
        ("ADPLL/DPLL", r"adpll|all-digital|digital pll|dpll"),
        ("CPPLL/analog", r"charge[- ]pump|cppll|analog pll"),
        ("Fractional-N", r"fractional")]
def classify(r):
    t = (r["title"] + " " + r["arch_technique"]).lower()
    for n, p in CATS:
        if re.search(p, t): return n
    return "Other/int-N"
for r in rows: r["_cat"] = classify(r)
clean = [r for r in rows if r["simulated"] != "Y"
         and "dll_not_pll" not in r["quality_flag"]
         and "non_pll_excluded" not in r["quality_flag"]
         and "fom_suspect" not in r["quality_flag"]
         and "excluded" not in r["quality_flag"]]
CATNAMES = [c for c, _ in CATS] + ["Other/int-N"]
CATCOLOR = {c: PALETTE[i] for i, c in enumerate(CATNAMES)}

def save(fig, name):
    for d in (ROOT/"figures", ROOT/"paper"):
        fig.savefig(d/f"{name}.png")
        fig.savefig(d/f"{name}.pdf")
    plt.close(fig); print(name)

# Fig 1 power vs jitter, colored by family, FoM diagonals
fig, ax = plt.subplots(figsize=(COL, 2.75))
import numpy as np
xs = np.logspace(-2, 2.3, 50)
for fom in (-240, -250, -260):
    # FoM = 10log10(P_mW * (jitter_s)^2); jitter_fs = 1e15*sqrt(10^(fom/10)/P)
    ys = 1e15 * np.sqrt(10**(fom/10) / xs)
    ax.plot(xs, ys, color=LIGHT, lw=0.7, ls="--", zorder=1)
    ax.text(xs[-1], ys[-1], f" {fom}", fontsize=6.5, color=GRAY, va="center")
for c in CATNAMES:
    pts = [(num(r, "power_mw"), num(r, "jitter_fs")) for r in clean
           if r["_cat"] == c and num(r, "power_mw") and num(r, "jitter_fs")]
    if pts:
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=9, alpha=0.72,
                   color=CATCOLOR[c], edgecolors="none", label=c, zorder=2)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Power (mW)"); ax.set_ylabel("RMS jitter (fs)")
ax.set_title("Power vs. jitter by family (FoM diagonals, dB)")
ax.legend(ncol=2, loc="lower left", fontsize=6.2, markerscale=1.4)
save(fig, "fig1_power_jitter")

# Fig 2/3 FoM by year: best + median + IQR band
fig, ax = plt.subplots(figsize=(COL, 2.4))
yrs, med, best, q1, q3 = [], [], [], [], []
for y in range(2003, 2027):
    v = sorted(num(r, "fom_jp_db") for r in clean if int(r["year"]) == y and num(r, "fom_jp_db"))
    if len(v) >= 4:
        yrs.append(y); med.append(statistics.median(v)); best.append(v[0])
        q1.append(v[len(v)//4]); q3.append(v[3*len(v)//4])
ax.fill_between(yrs, q1, q3, color=C["sky"], alpha=0.35, lw=0, label="Interquartile")
ax.plot(yrs, med, "o-", color=C["blue"], label="Median")
ax.plot(yrs, best, "s--", color=C["vermillion"], label="Best")
ax.set_xlabel("Year"); ax.set_ylabel(r"FoM$_{JP}$ (dB)")
ax.set_title("Jitter–power FoM by year"); ax.legend(loc="lower left")
save(fig, "fig3_fom_year")

# Jitter by year
fig, ax = plt.subplots(figsize=(COL, 2.4))
yrs, med, best = [], [], []
for y in range(2003, 2027):
    v = sorted(num(r, "jitter_fs") for r in clean if int(r["year"]) == y and num(r, "jitter_fs"))
    if len(v) >= 4:
        yrs.append(y); med.append(statistics.median(v)); best.append(v[0])
ax.plot(yrs, med, "o-", color=C["blue"], label="Median")
ax.plot(yrs, best, "s--", color=C["vermillion"], label="Best")
ax.set_yscale("log"); ax.set_xlabel("Year"); ax.set_ylabel("RMS jitter (fs)")
ax.set_title("Reported jitter by year"); ax.legend()
save(fig, "fig9_jitter_year")

# Corpus by year/venue group
fig, ax = plt.subplots(figsize=(COL, 2.4))
groups = {"ISSCC/JSSC": ["ISSCC", "JSSC"], "VLSI/CICC/RFIC": ["VLSI", "CICC", "RFIC"],
          "ESSCIRC/A-SSCC": ["ESSCIRC", "A-SSCC"],
          "TCAS/TMTT/TVLSI": ["TCAS-I", "TCAS-II", "TMTT", "TVLSI"],
          "ISCAS/DAC": ["ISCAS", "DAC"]}
yrs = list(range(2003, 2027)); bottom = [0]*len(yrs)
for g, vs in groups.items():
    vals = [sum(1 for r in rows if int(r["year"]) == y and r["venue"] in vs) for y in yrs]
    ax.bar(yrs, vals, bottom=bottom, label=g, width=0.85)
    bottom = [b+v for b, v in zip(bottom, vals)]
ax.set_xlabel("Year"); ax.set_ylabel("Designs in corpus")
ax.set_title("Corpus coverage (collection scope)"); ax.legend(fontsize=6.2, ncol=2)
save(fig, "fig16_year_venue")

# Family share by era (100% stacked)
fig, ax = plt.subplots(figsize=(COL, 2.5))
eras = [(2003, 2009), (2010, 2014), (2015, 2019), (2020, 2026)]
labels = [f"{a}–{b}" for a, b in eras]; bottom = [0]*4
for c in CATNAMES:
    vals = []
    for lo, hi in eras:
        sub = [r for r in rows if lo <= int(r["year"]) <= hi]
        vals.append(100*sum(1 for r in sub if r["_cat"] == c)/max(len(sub), 1))
    ax.bar(labels, vals, bottom=bottom, label=c, color=CATCOLOR[c], width=0.62)
    bottom = [b+v for b, v in zip(bottom, vals)]
ax.set_ylabel("Share of designs (%)"); ax.set_title("Architecture share by era")
ax.legend(fontsize=6.0, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.14))
save(fig, "fig6_arch_era")

# Family FoM box plot, sorted by median
fig, ax = plt.subplots(figsize=(COL, 2.7))
data = []
for c in CATNAMES:
    v = [num(r, "fom_jp_db") for r in clean if r["_cat"] == c and num(r, "fom_jp_db")]
    if len(v) >= 8: data.append((statistics.median(v), c, v))
data.sort()
bp = ax.boxplot([d[2] for d in data], vert=False, patch_artist=True,
                tick_labels=[f"{d[1]} (n={len(d[2])})" for d in data],
                medianprops=dict(color=INK, lw=1.1),
                boxprops=dict(facecolor="#EAF2F8", edgecolor=C["blue"]),
                whiskerprops=dict(color=GRAY), capprops=dict(color=GRAY),
                flierprops=dict(marker="o", ms=2.2, mfc=GRAY, mec="none", alpha=0.6))
ax.set_xlabel(r"FoM$_{JP}$ (dB)"); ax.set_title("FoM distribution by family")
ax.tick_params(labelsize=6.8)
save(fig, "fig7_fom_category")

# Jitter vs fractional spur
fig, ax = plt.subplots(figsize=(COL, 2.6))
for c in CATNAMES:
    pts = [(num(r, "frac_spur_dbc"), num(r, "jitter_fs")) for r in clean
           if r["_cat"] == c and num(r, "frac_spur_dbc") and num(r, "jitter_fs")]
    if pts:
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=11, alpha=0.75,
                   color=CATCOLOR[c], edgecolors="none", label=c)
ax.set_yscale("log"); ax.set_xlabel("Fractional spur (dBc)")
ax.set_ylabel("RMS jitter (fs)"); ax.set_title("Jitter vs. fractional spur")
ax.legend(fontsize=6.0, ncol=2, loc="upper right")
save(fig, "fig2_jitter_spur")

# Category median FoM by era
fig, ax = plt.subplots(figsize=(COL, 2.55))
for c in CATNAMES:
    xs, ys = [], []
    for lo, hi in eras:
        v = [num(r, "fom_jp_db") for r in clean if r["_cat"] == c
             and lo <= int(r["year"]) <= hi and num(r, "fom_jp_db")]
        if len(v) >= 5: xs.append((lo+hi)/2); ys.append(statistics.median(v))
    if len(xs) >= 2:
        ax.plot(xs, ys, "o-", ms=3.4, color=CATCOLOR[c], label=c)
ax.set_xlabel("Era"); ax.set_ylabel(r"Median FoM$_{JP}$ (dB)")
ax.set_title("Median FoM trajectory by family")
ax.legend(fontsize=6.0, ncol=2, loc="lower left")
save(fig, "fig12_cat_fom_era")

# Median power / jitter by family
fig, axes = plt.subplots(1, 2, figsize=(COL, 2.55), sharey=True)
names, powers, jitters = [], [], []
for c in CATNAMES:
    pv = [num(r, "power_mw") for r in clean if r["_cat"] == c and num(r, "power_mw")]
    jv = [num(r, "jitter_fs") for r in clean if r["_cat"] == c and num(r, "jitter_fs")]
    if len(pv) >= 8 and len(jv) >= 8:
        names.append(c); powers.append(statistics.median(pv)); jitters.append(statistics.median(jv))
order = sorted(range(len(names)), key=lambda i: jitters[i])
names = [names[i] for i in order]; powers = [powers[i] for i in order]; jitters = [jitters[i] for i in order]
axes[0].barh(names, powers, color=C["blue"], height=0.62)
axes[0].set_xscale("log"); axes[0].set_xlabel("Median power (mW)")
axes[1].barh(names, jitters, color=C["vermillion"], height=0.62)
axes[1].set_xscale("log"); axes[1].set_xlabel("Median jitter (fs)")
for a in axes: a.tick_params(labelsize=6.6)
fig.suptitle("Operating point by family", fontsize=8.5)
save(fig, "fig13_cat_power_jitter")

# Tuning range vs jitter / area vs process (scatter, era color)
def scatter_era(name, xk, yk, xl, yl, title):
    fig, ax = plt.subplots(figsize=(COL, 2.5))
    for (lo, hi), col in zip(eras, PALETTE):
        pts = [(num(r, xk), num(r, yk)) for r in clean
               if lo <= int(r["year"]) <= hi and num(r, xk) and num(r, yk)]
        if pts:
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=11, alpha=0.7,
                       color=col, edgecolors="none", label=f"{lo}–{hi}")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title); ax.legend(fontsize=6.4)
    save(fig, name)
scatter_era("fig14_tuning_jitter", "tuning_range_pct", "jitter_fs",
            "Tuning range (%)", "RMS jitter (fs)", "Tuning range vs. jitter")
scatter_era("fig15_area_process", "process_nm", "area_mm2",
            "Process node (nm)", "Area (mm$^2$)", "Area vs. process node")

# LC vs ring
fig, ax = plt.subplots(figsize=(COL, 2.45))
def osc(r):
    t = (r["oscillator"] + " " + r["title"]).lower()
    if "ring" in t or " ro" in t: return "Ring"
    if "lc" in t: return "LC"
    return None
data = []
for o in ("LC", "Ring"):
    v = [num(r, "fom_jp_db") for r in clean if osc(r) == o and num(r, "fom_jp_db")]
    data.append(v)
bp = ax.boxplot(data, vert=False, patch_artist=True,
                tick_labels=[f"LC (n={len(data[0])})", f"Ring (n={len(data[1])})"],
                medianprops=dict(color=INK, lw=1.1),
                boxprops=dict(facecolor="#EAF2F8", edgecolor=C["blue"]),
                whiskerprops=dict(color=GRAY), capprops=dict(color=GRAY),
                flierprops=dict(marker="o", ms=2.2, mfc=GRAY, mec="none", alpha=0.6))
for i, v in enumerate(data):
    ax.text(statistics.median(v), i+1.32, f"median {statistics.median(v):.1f} dB",
            fontsize=7, ha="center", color=GRAY)
ax.set_xlabel(r"FoM$_{JP}$ (dB)"); ax.set_title("LC vs. ring oscillator loops")
save(fig, "fig11_oscillator")

# Params by year (4 panels)
fig, axes = plt.subplots(2, 2, figsize=(COL, 3.1), sharex=True)
panels = [("power_mw", "Median power (mW)"), ("area_mm2", "Median area (mm$^2$)"),
          ("process_nm", "Median node (nm)"), ("f_center_ghz", "Median $f_{out}$ (GHz)")]
for ax, (k, yl) in zip(axes.flat, panels):
    xs, ys = [], []
    for y in range(2003, 2027):
        v = [num(r, k) for r in clean if int(r["year"]) == y and num(r, k)]
        if len(v) >= 4: xs.append(y); ys.append(statistics.median(v))
    ax.plot(xs, ys, "o-", ms=2.8, color=C["blue"])
    ax.set_ylabel(yl, fontsize=7.2); ax.tick_params(labelsize=6.6)
axes[1, 0].set_xlabel("Year"); axes[1, 1].set_xlabel("Year")
fig.suptitle("Median design parameters by year", fontsize=8.5)
save(fig, "fig8_params_year")

# Reporting rates
fig, ax = plt.subplots(figsize=(COL, 2.55))
fields = [("process_nm", "Process"), ("power_mw", "Power"), ("area_mm2", "Area"),
          ("jitter_fs", "Jitter"), ("f_center_ghz", "Output freq."),
          ("ref_spur_dbc", "Reference spur"), ("frac_spur_dbc", "Fractional spur"),
          ("jitter_integration", "Integration band")]
rates = []
for k, lab in fields:
    if k == "jitter_integration":
        n = sum(1 for r in rows if r.get("jitter_integration"))
    else:
        n = sum(1 for r in rows if num(r, k) is not None)
    rates.append((100*n/len(rows), lab))
rates.sort()
bars = ax.barh([r[1] for r in rates], [r[0] for r in rates],
               color=[C["vermillion"] if r[0] < 25 else C["blue"] for r in rates], height=0.62)
for b, (v, _) in zip(bars, rates):
    ax.text(v+1.2, b.get_y()+b.get_height()/2, f"{v:.0f}%", va="center", fontsize=7, color=GRAY)
ax.set_xlim(0, 100); ax.set_xlabel(f"Reporting rate (% of {len(rows):,} designs)")
ax.set_title("What the literature reports"); ax.tick_params(labelsize=7)
save(fig, "fig4_reporting")

# Spur frontier by year
fig, ax = plt.subplots(figsize=(COL, 2.4))
for k, lab, col, mk in [("ref_spur_dbc", "Best reference spur", C["blue"], "o"),
                        ("frac_spur_dbc", "Best fractional spur", C["vermillion"], "s")]:
    xs, ys = [], []
    for y in range(2003, 2027):
        v = [num(r, k) for r in clean if int(r["year"]) == y and num(r, k)]
        if len(v) >= 3: xs.append(y); ys.append(min(v))
    ax.plot(xs, ys, mk+"-", ms=3.2, color=col, label=lab)
ax.set_xlabel("Year"); ax.set_ylabel("Spur (dBc)")
ax.set_title("Best reported spurs by year"); ax.legend(fontsize=6.6)
save(fig, "fig10_spur_year")

# Venues
fig, ax = plt.subplots(figsize=(COL, 2.5))
cnt = Counter(r["venue"] for r in rows).most_common()
bars = ax.barh([c[0] for c in cnt][::-1], [c[1] for c in cnt][::-1],
               color=C["blue"], height=0.64)
for b, (_, v) in zip(bars, cnt[::-1]):
    ax.text(v+3, b.get_y()+b.get_height()/2, str(v), va="center", fontsize=7, color=GRAY)
ax.set_xlabel("Designs"); ax.set_title("Corpus by venue"); ax.tick_params(labelsize=7)
save(fig, "fig5_venues")
print("done")
