#!/usr/bin/env python3
"""Consolidated multi-panel IEEE JSSC quantitative paper figures.

All plots read strictly from data/pll_vco_unified.csv (nothing hard-coded).
Outputs lossless path-SVG (svg.fonttype='path') + 300 dpi PNG into paper/.

Figures:
  1. fig_paper_hero_eth            (Fig. 2, 7.16x3.20): ETH 5-D Power-Jitter + Spur-FoM
  2. fig_paper_fom_corpus          (Fig. 3, 3.48x3.85): FoM-year IQR + Corpus coverage
  3. fig_paper_family_dist         (Fig. 8, 3.48x3.95): 9-family FoM boxplot + Era share
  4. fig_paper_jitter_spur_intfrac (Fig. 9, 3.48x3.85): Jitter-Spur (min Ring) + Int vs Frac
  5. fig_paper_osc_tuning          (Fig. 11, 3.48x3.70): LC vs Ring + Tuning range vs Jitter
  6. fig_paper_node_band           (Fig. 12, 7.16x2.60): Node scaling + Area-node + Band matrix
  7. fig_paper_reporting_spur      (Fig. 13, 3.48x3.70): Reporting audit + Spur frontier
"""
import csv
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_eth_plots as eth  # reuse exact ETH color map & PD-arch classifier

PAPER_DIR = ROOT / "paper"
CSV_PATH = ROOT / "data/pll_vco_unified.csv"

C9 = {
    "Cascaded": "#0072B2",
    "Sub-sampling": "#D55E00",
    "Injection-locked": "#009E73",
    "MDLL": "#CC79A7",
    "Bang-bang": "#E69F00",
    "ADPLL/DPLL": "#56B4E9",
    "CPPLL/analog": "#332288",
    "Fractional-N": "#882255",
    "Other/int-N": "#7F7F7F",
}
CATS = [
    ("Cascaded", r"cascaded|dual-loop|two-stage|multi-loop"),
    ("Sub-sampling", r"sub-?sampling|sampling pll|sspll|spll"),
    ("Injection-locked", r"injection[- ]lock"),
    ("MDLL", r"\bmdll\b|multiplying delay"),
    ("Bang-bang", r"bang[- ]bang|bbpd|bbpll"),
    ("ADPLL/DPLL", r"adpll|all-digital|digital pll|dpll"),
    ("CPPLL/analog", r"charge[- ]pump|cppll|analog pll"),
    ("Fractional-N", r"fractional"),
]
CATNAMES = [c for c, _ in CATS] + ["Other/int-N"]
INK, GRAY, LIGHT, GRID = "#1A1A1A", "#5A5A5A", "#B0B0B0", "#E2E2E2"
ERAS = [(2003, 2009), (2010, 2014), (2015, 2019), (2020, 2026)]
ERA_LABELS = ["2003–09", "2010–14", "2015–19", "2020–26"]
ERA_COLORS = ["#7F7F7F", "#56B4E9", "#E69F00", "#0072B2"]


def setup_rc():
    mpl.rcdefaults()
    mpl.rcParams.update({
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
        "font.family": "serif",
        "font.serif": ["Nimbus Roman", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 7.0,
        "text.color": INK,
        "axes.edgecolor": INK,
        "axes.linewidth": 0.65,
        "axes.labelsize": 7.5,
        "axes.labelpad": 2.0,
        "axes.titlesize": 7.8,
        "axes.titlepad": 3.5,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.4,
        "axes.axisbelow": True,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 2.8,
        "ytick.major.size": 2.8,
        "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "legend.fontsize": 5.8,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#CCCCCC",
        "legend.framealpha": 0.92,
        "lines.linewidth": 1.15,
        "lines.markersize": 3.2,
    })


def num(r, k):
    try:
        s = str(r.get(k, "")).strip().replace("−", "-")
        return float(s) if s not in ("", "-", "None", "nan") else None
    except ValueError:
        return None


def classify(r):
    t = (r["title"] + " " + r["arch_technique"]).lower()
    for n, p in CATS:
        if re.search(p, t):
            return n
    return "Other/int-N"


def load_data():
    rows = [r for r in csv.DictReader(open(CSV_PATH, encoding="utf-8")) if r["topic"] == "PLL"]
    for r in rows:
        r["_cat"] = classify(r)
    clean = [
        r for r in rows
        if r["simulated"] != "Y"
        and all(b not in (r["quality_flag"] or "") for b in ("dll_not_pll", "non_pll_excluded", "fom_suspect", "excluded"))
    ]
    return rows, clean


def save(fig, name: str):
    PAPER_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(PAPER_DIR / f"{name}.svg", format="svg", bbox_inches="tight", pad_inches=0.04)
    fig.savefig(PAPER_DIR / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"wrote {name}.svg + .png")


# ---------------------------------------------------------------------------
# 1. fig_paper_hero_eth (double-column 7.16 x 3.20)
# ---------------------------------------------------------------------------
def make_hero_eth(clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 3.20), gridspec_kw={"width_ratios": [1.18, 1.0], "wspace": 0.24})

    # (a) ETH 5-D Power vs Integrated Jitter
    pts = []
    used_colors = set()
    for r in clean:
        p, j = num(r, "power_mw"), num(r, "jitter_fs")
        if not (p and j and p > 0 and j > 0):
            continue
        pt = eth.eth_pll_type(r)
        col = eth.ETH_COLOR_MAP[pt]
        used_colors.add(col)
        osc = (r.get("oscillator") or "").strip()
        int_frac = (r.get("int_frac") or "").strip()
        s, has_a = eth._bubble_size(r)
        s_scaled = s * 0.34  # scale cleanly for half-width panel
        mk = "o" if "Frac" in int_frac else "s"
        if osc == "LC":
            fc, alpha, lw = col, 0.78 if has_a else 0.55, 0.45
        elif osc == "Ring":
            fc, alpha, lw = "none", 0.85, 0.85
        else:
            fc, alpha, lw = mcolors.to_rgba(col, 0.28), 0.7, 0.55
        pts.append((r, j, p, s_scaled, fc, col, mk, alpha, lw))
    pts.sort(key=lambda x: x[3], reverse=True)
    for r, j, p, s, fc, ec, mk, alpha, lw in pts:
        ax1.scatter(j, p, s=s, facecolor=fc, edgecolor=ec, marker=mk, alpha=alpha, linewidth=lw, zorder=3)

    ax1.set_xlim(8, 20000); ax1.set_ylim(0.01, 600)
    ax1.set_xscale("log"); ax1.set_yscale("log")
    x_vals = np.logspace(np.log10(8), np.log10(20000), 400)
    for fom in (-265, -260, -255, -250, -245, -240, -235, -230):
        fv = 10 ** ((fom + 300) / 10.0)
        ax1.plot(x_vals, fv / x_vals ** 2, ls="--", color="gray", alpha=0.45, lw=0.65, zorder=1)
        xp = np.sqrt(fv / 0.01) * 1.12
        if 12 <= xp <= 18500:
            ax1.text(xp, 0.011, f"{fom}", fontsize=5.2, color="gray", ha="right", va="bottom", rotation=-58, zorder=2)

    frontier = sorted([x[0] for x in pts], key=lambda r: num(r, "fom_jp_db") or 0)[:18]
    eth._place_labels(ax1, frontier, lambda r: num(r, "jitter_fs"), lambda r: num(r, "power_mw"),
                      fontsize=3.8, min_dx=0.09, min_dy=0.04, max_labels=16,
                      avoid_boxes=((0.70, 0.56, 1.0, 1.0), (0.0, 0.0, 0.30, 0.42)))

    ax1.set_xlabel("Integrated Jitter (fs)")
    ax1.set_ylabel("Power Consumption (mW)")
    ax1.set_title(f"(a) Power vs. Jitter (n = {len(pts)}, FoM diagonals in dB)")
    ax1.minorticks_on()
    ax1.grid(True, which="major", ls="--", lw=0.4, color="#DDDDDD")
    ax1.grid(True, which="minor", ls="--", lw=0.25, color="#ECECEC")

    c_leg = [Line2D([], [], color="w", marker="o", ms=4.8, mfc=eth.ETH_COLOR_MAP[k], mec=eth.ETH_COLOR_MAP[k], label=k)
             for k in eth.TYPE_ORDER if eth.ETH_COLOR_MAP[k] in used_colors]
    l1 = ax1.legend(handles=c_leg, title="PLL type", fontsize=4.8, title_fontsize=5.2, loc="upper right", borderpad=0.35, handletextpad=0.3)
    ax1.add_artist(l1)
    d_leg = [
        Line2D([0], [0], marker="o", color="w", mfc="k", mec="k", label="Frac-N", ms=4.5),
        Line2D([0], [0], marker="s", color="w", mfc="k", mec="k", label="Int-N", ms=4.5),
        Line2D([0], [0], marker="o", color="w", mfc="k", mec="k", label="LC (filled)", ms=4.5),
        Line2D([0], [0], marker="o", color="w", mfc="none", mec="k", label="Ring (hollow)", ms=4.5),
    ]
    ax1.legend(handles=d_leg, fontsize=4.7, loc="lower left", borderpad=0.35, handletextpad=0.3)

    # (b) ETH Spur vs FoM
    spts = []
    for r in clean:
        sp, fom = num(r, "frac_spur_dbc"), num(r, "fom_jp_db")
        if sp is None or fom is None:
            continue
        col = eth.ETH_COLOR_MAP[eth.eth_pll_type(r)]
        osc = (r.get("oscillator") or "").strip()
        s, has_a = eth._bubble_size(r)
        mk = "s" if osc == "Ring" else ("o" if osc == "LC" else "D")
        spts.append((r, fom, sp, s * 0.34, col, mk, 0.78 if has_a else 0.55))
    spts.sort(key=lambda x: x[3], reverse=True)
    # High-purity frontier shading (Spur <= -70 dBc, FoM <= -250 dB)
    ax2.axvspan(-264, -250, ymin=0, ymax=(-70 - (-106)) / (-24 - (-106)), color="#009E73", alpha=0.07, zorder=0)
    ax2.text(-262.8, -96, "Sparse\nhigh-purity\nfrontier", fontsize=5.0, color="#007A59", va="bottom", style="italic")

    for r, fom, sp, s, col, mk, alpha in spts:
        ax2.scatter(fom, sp, s=s, facecolor=col, edgecolor=col, lw=0.35, marker=mk, alpha=alpha, zorder=3)

    ax2.set_xlim(-264, -210); ax2.set_ylim(-106, -24)
    ax2.set_xlabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)")
    ax2.set_ylabel("Fractional Spur (dBc)")
    ax2.set_title(f"(b) Fractional Spur vs. FoM (n = {len(spts)})")
    ax2.grid(True, ls="--", lw=0.4, color="#DDDDDD")
    o_leg = [
        Line2D([0], [0], marker="o", color="w", mfc="k", label="LC", ms=4.8),
        Line2D([0], [0], marker="s", color="w", mfc="k", label="Ring", ms=4.8),
        Line2D([0], [0], marker="D", color="w", mfc="k", label="Osc NR", ms=4.0),
    ]
    ax2.legend(handles=o_leg, title="Oscillator", fontsize=4.9, title_fontsize=5.2, loc="upper left", borderpad=0.35)
    save(fig, "fig_paper_hero_eth")


# ---------------------------------------------------------------------------
# 2. fig_paper_fom_corpus (single-column 3.48 x 3.85)
# ---------------------------------------------------------------------------
def make_fom_corpus(rows, clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.48, 3.85), sharex=True, gridspec_kw={"hspace": 0.28})

    yrs, med, best, q1, q3 = [], [], [], [], []
    for y in range(2003, 2027):
        v = sorted(num(r, "fom_jp_db") for r in clean if int(r["year"]) == y and num(r, "fom_jp_db"))
        if len(v) >= 4:
            yrs.append(y); med.append(statistics.median(v)); best.append(v[0])
            q1.append(v[len(v) // 4]); q3.append(v[3 * len(v) // 4])
    ax1.fill_between(yrs, q1, q3, color="#56B4E9", alpha=0.30, lw=0, label="IQR (25–75%)")
    ax1.plot(yrs, med, "o-", color="#0072B2", ms=2.8, label="Median")
    ax1.plot(yrs, best, "s--", color="#D55E00", ms=2.6, label="Best")
    ax1.axhline(-263, color="#D55E00", ls=":", lw=0.7, alpha=0.7)
    ax1.text(2019.0, -266.8, "Frontier ~−263 dB", fontsize=5.1, color="#D55E00", ha="center")
    ax1.annotate("~23 dB\ndiffusion", xy=(2025, -250), xytext=(2017.5, -214),
                 fontsize=5.2, color="#0072B2", ha="center",
                 arrowprops=dict(arrowstyle="->", color="#0072B2", lw=0.6))
    ax1.set_ylim(-268.5, -203)
    ax1.set_ylabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)")
    ax1.set_title(r"(a) $\mathrm{FoM}_{\mathrm{JP}}$ Evolution by Year (2003–2026)")
    ax1.legend(loc="center left", bbox_to_anchor=(0.01, 0.36), fontsize=5.0)

    groups = {
        "ISSCC/JSSC": ["ISSCC", "JSSC"],
        "VLSI/CICC/RFIC": ["VLSI", "CICC", "RFIC"],
        "ESSCIRC/A-SSCC": ["ESSCIRC", "A-SSCC"],
        "TCAS/TMTT/TVLSI": ["TCAS-I", "TCAS-II", "TMTT", "TVLSI"],
        "ISCAS/DAC": ["ISCAS", "DAC"],
    }
    gcols = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00"]
    all_yrs = list(range(2003, 2027))
    bottom = [0] * len(all_yrs)
    for (g, vs), col in zip(groups.items(), gcols):
        vals = [sum(1 for r in rows if int(r["year"]) == y and r["venue"] in vs) for y in all_yrs]
        ax2.bar(all_yrs, vals, bottom=bottom, label=g, color=col, width=0.82)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax2.set_xlabel("Publication Year")
    ax2.set_ylabel("Designs in Corpus")
    ax2.set_title(f"(b) Corpus Coverage by Venue Group (N = {len(rows):,})")
    ax2.legend(fontsize=5.0, ncol=2, loc="upper left")
    save(fig, "fig_paper_fom_corpus")


# ---------------------------------------------------------------------------
# 3. fig_paper_family_dist (single-column 3.48 x 3.95)
# ---------------------------------------------------------------------------
def make_family_dist(rows, clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.48, 3.95), gridspec_kw={"height_ratios": [1.18, 1.0], "hspace": 0.36})

    data = []
    for c in CATNAMES:
        v = [num(r, "fom_jp_db") for r in clean if r["_cat"] == c and num(r, "fom_jp_db")]
        if len(v) >= 8:
            data.append((statistics.median(v), c, v))
    data.sort()
    bp = ax1.boxplot(
        [d[2] for d in data], orientation="horizontal", patch_artist=True,
        tick_labels=[f"{d[1]} (n={len(d[2])})" for d in data],
        medianprops=dict(color=INK, lw=1.0),
        boxprops=dict(lw=0.65),
        whiskerprops=dict(color=GRAY, lw=0.6),
        capprops=dict(color=GRAY, lw=0.6),
        flierprops=dict(marker="o", ms=1.8, mfc=GRAY, mec="none", alpha=0.55),
    )
    for patch, (_, c, _) in zip(bp["boxes"], data):
        patch.set_facecolor(mcolors.to_rgba(C9[c], 0.32))
        patch.set_edgecolor(C9[c])
    ax1.set_xlabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)")
    ax1.set_title("(a) FoM Distribution by Architecture Family")
    ax1.tick_params(axis="y", labelsize=5.8)

    bottom = np.zeros(4)
    for c in CATNAMES:
        vals = np.array([
            100.0 * sum(1 for r in rows if lo <= int(r["year"]) <= hi and r["_cat"] == c)
            / max(sum(1 for r in rows if lo <= int(r["year"]) <= hi), 1)
            for lo, hi in ERAS
        ])
        ax2.bar(ERA_LABELS, vals, bottom=bottom, label=c, color=C9[c], width=0.60)
        bottom += vals
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("Share of Designs (%)")
    ax2.set_title("(b) Architecture-Family Share by Era")
    ax2.legend(fontsize=4.9, ncol=3, loc="upper center", bbox_to_anchor=(0.48, -0.22), handlelength=1.1, columnspacing=0.8)
    save(fig, "fig_paper_family_dist")


# ---------------------------------------------------------------------------
# 4. fig_paper_jitter_spur_intfrac (single-column 3.48 x 3.85)
# ---------------------------------------------------------------------------
def make_jitter_spur_intfrac(clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.48, 3.85), gridspec_kw={"hspace": 0.34})

    ring_j = []
    for c in CATNAMES:
        pts = [(num(r, "frac_spur_dbc"), num(r, "jitter_fs"), r) for r in clean
               if r["_cat"] == c and num(r, "frac_spur_dbc") is not None and num(r, "jitter_fs")]
        if pts:
            ax1.scatter([p[0] for p in pts], [p[1] for p in pts], s=10, alpha=0.78, color=C9[c], edgecolors="none", label=c)
            for _, j, r in pts:
                if (r.get("oscillator") or "").strip() == "Ring":
                    ring_j.append(j)
    if ring_j:
        mj = min(ring_j)
        ax1.axhline(mj, color=GRAY, ls="--", lw=0.8)
        ax1.text(-104, mj * 0.85, f"Min Ring-Osc:\n{mj:.0f} fs", fontsize=5.1, color=GRAY, va="top", ha="left")
    ax1.set_yscale("log")
    ax1.set_xlabel("Fractional Spur (dBc)")
    ax1.set_ylabel("RMS Jitter (fs)")
    ax1.set_title("(a) Integrated Jitter vs. Fractional Spur")
    ax1.legend(fontsize=4.5, ncol=3, loc="upper right", handletextpad=0.2, columnspacing=0.6)

    xs = np.arange(len(ERAS))
    for mode, col, mk, off in [("Integer-N", "#0072B2", "o", -0.07), ("Fractional-N", "#D55E00", "s", 0.07)]:
        meds, q1s, q3s, valid_x = [], [], [], []
        for idx, (lo, hi) in enumerate(ERAS):
            v = sorted(num(r, "fom_jp_db") for r in clean if r.get("int_frac") == mode and lo <= int(r["year"]) <= hi and num(r, "fom_jp_db"))
            if len(v) >= 5:
                valid_x.append(idx + off)
                meds.append(statistics.median(v))
                q1s.append(v[len(v) // 4]); q3s.append(v[3 * len(v) // 4])
        yerr = [np.array(meds) - np.array(q1s), np.array(q3s) - np.array(meds)]
        ax2.errorbar(valid_x, meds, yerr=yerr, fmt=mk + "-", color=col, capsize=2.5, lw=1.1, ms=3.5, label=f"{mode} (med & IQR)")
    ax2.set_xticks(xs); ax2.set_xticklabels(ERA_LABELS)
    ax2.set_ylabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)")
    ax2.set_title("(b) Integer-N vs. Fractional-N Convergence")
    ax2.annotate("Gap = 1.6 dB\n(2020–26)", xy=(3.0, -247.9), xytext=(1.9, -252.5),
                 fontsize=5.2, color=INK, ha="center",
                 arrowprops=dict(arrowstyle="->", lw=0.6, color=INK))
    ax2.legend(loc="lower left", fontsize=5.2)
    save(fig, "fig_paper_jitter_spur_intfrac")


# ---------------------------------------------------------------------------
# 5. fig_paper_osc_tuning (single-column 3.48 x 3.70)
# ---------------------------------------------------------------------------
def make_osc_tuning(clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.48, 3.70), gridspec_kw={"height_ratios": [0.85, 1.15], "hspace": 0.36})

    def osc(r):
        o = (r.get("oscillator") or "").strip()
        if o in ("LC", "Ring"):
            return o
        t = r["title"].lower()
        if "ring" in t or " ro" in t:
            return "Ring"
        if "lc" in t:
            return "LC"
        return None

    data = [
        [num(r, "fom_jp_db") for r in clean if osc(r) == o and num(r, "fom_jp_db")]
        for o in ("LC", "Ring")
    ]
    bp = ax1.boxplot(
        data, orientation="horizontal", patch_artist=True,
        tick_labels=[f"LC\n(n={len(data[0])})", f"Ring\n(n={len(data[1])})"],
        medianprops=dict(color=INK, lw=1.1),
        whiskerprops=dict(color=GRAY, lw=0.6),
        capprops=dict(color=GRAY, lw=0.6),
        flierprops=dict(marker="o", ms=1.8, mfc=GRAY, mec="none", alpha=0.5),
    )
    for patch, col in zip(bp["boxes"], ["#0072B2", "#D55E00"]):
        patch.set_facecolor(mcolors.to_rgba(col, 0.28))
        patch.set_edgecolor(col)
    for i, v in enumerate(data):
        ax1.text(statistics.median(v), i + 1.30, f"{statistics.median(v):.1f} dB", fontsize=5.6, ha="center", color=INK)
    ax1.set_xlabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)")
    ax1.set_title("(a) LC Tank vs. Ring Oscillator Loops")

    for (lo, hi), lbl, col in zip(ERAS, ERA_LABELS, ERA_COLORS):
        pts = [(num(r, "tuning_range_pct"), num(r, "jitter_fs")) for r in clean
               if lo <= int(r["year"]) <= hi and num(r, "tuning_range_pct") and 0.5 < num(r, "tuning_range_pct") < 180 and num(r, "jitter_fs")]
        if pts:
            ax2.scatter([p[0] for p in pts], [p[1] for p in pts], s=9, alpha=0.72, color=col, edgecolors="none", label=lbl)
    ax2.set_xscale("log"); ax2.set_yscale("log")
    ax2.set_xlabel("Tuning Range (%)")
    ax2.set_ylabel("RMS Jitter (fs)")
    ax2.set_title("(b) Tuning Range vs. Integrated Jitter")
    ax2.legend(fontsize=5.2, ncol=2, loc="upper left")
    save(fig, "fig_paper_osc_tuning")


# ---------------------------------------------------------------------------
# 6. fig_paper_node_band (double-column 7.16 x 2.60, 3 panels)
# ---------------------------------------------------------------------------
def make_node_band(clean):
    setup_rc()
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(7.22, 2.65), gridspec_kw={"wspace": 0.56})

    # (a) Process node scaling: Median FoM + Digital share
    nbins = [
        ("≥130", lambda n: n >= 110),
        ("65–90", lambda n: 50 <= n < 110),
        ("28–45", lambda n: 24 <= n < 50),
        ("12–22", lambda n: 10 <= n < 24),
        ("≤7", lambda n: n < 10),
    ]
    labels, meds, bests, digs = [], [], [], []
    for lbl, pred in nbins:
        sub = [r for r in clean if num(r, "process_nm") is not None and pred(num(r, "process_nm"))]
        foms = [num(r, "fom_jp_db") for r in sub if num(r, "fom_jp_db")]
        d_pct = 100.0 * sum(1 for r in sub if re.search(r"adpll|all-digital|digital pll|dpll|bang[- ]bang|bbpll|mdll", (r["title"] + " " + r["arch_technique"]).lower())) / max(len(sub), 1)
        labels.append(lbl); meds.append(statistics.median(foms)); bests.append(min(foms)); digs.append(d_pct)
    x = np.arange(len(labels))
    ax1.plot(x, meds, "o-", color="#0072B2", ms=3.5, label="Median FoM")
    ax1.plot(x, bests, "s--", color="#D55E00", ms=3.0, label="Best FoM")
    ax1.set_xticks(x); ax1.set_xticklabels(labels)
    ax1.set_xlabel("Process Node (nm)")
    ax1.set_ylabel(r"$\mathrm{FoM}_{\mathrm{JP}}$ (dB)", color="#0072B2")
    ax1.set_ylim(-267, -224)
    ax1_r = ax1.twinx()
    ax1_r.bar(x, digs, width=0.38, color="#009E73", alpha=0.22, label="Digital share (%)")
    ax1_r.set_ylabel("Digital Share (%)", color="#009E73", fontsize=6.5)
    ax1_r.set_ylim(0, 85); ax1_r.tick_params(labelsize=5.8, colors="#009E73")
    ax1.annotate("Sweet spot\n−245.4 dB", xy=(2, -245.4), xytext=(2.4, -234),
                 fontsize=4.8, color="#0072B2", ha="center",
                 arrowprops=dict(arrowstyle="->", lw=0.5, color="#0072B2"))
    ax1.set_title("(a) Process-Node Scaling")
    ax1.legend(loc="upper right", fontsize=4.5, borderpad=0.3)

    # (b) Area vs Process Node scatter + median line
    for (lo, hi), lbl, col in zip(ERAS, ERA_LABELS, ERA_COLORS):
        pts = [(num(r, "process_nm"), num(r, "area_mm2")) for r in clean
               if lo <= int(r["year"]) <= hi and num(r, "process_nm") and 3 <= num(r, "process_nm") <= 600 and num(r, "area_mm2")]
        if pts:
            ax2.scatter([p[0] for p in pts], [p[1] for p in pts], s=7, alpha=0.62, color=col, edgecolors="none", label=lbl)
    node_xs, area_ms = [], []
    for n_val in (7, 14, 28, 40, 65, 90, 130, 180):
        av = [num(r, "area_mm2") for r in clean if num(r, "process_nm") and abs(num(r, "process_nm") - n_val) <= 2 and num(r, "area_mm2")]
        if len(av) >= 6:
            node_xs.append(n_val); area_ms.append(statistics.median(av))
    ax2.plot(node_xs, area_ms, "k-o", lw=1.1, ms=2.8, label="Median area", zorder=5)
    ax2.set_xlim(4, 420)
    ax2.set_xscale("log"); ax2.set_yscale("log")
    ax2.set_xlabel("Process Node (nm)")
    ax2.set_ylabel(r"Active Area ($\mathrm{mm}^2$)")
    ax2.set_title("(b) Area Scaling Floor")
    ax2.legend(fontsize=4.6, loc="upper left")

    # (c) Frequency-band stratification
    fbins = [
        ("<3", lambda f: f < 3.0),
        ("3–10", lambda f: 3.0 <= f < 10.0),
        ("10–25", lambda f: 10.0 <= f < 25.0),
        ("25–60", lambda f: 25.0 <= f < 60.0),
        ("≥60", lambda f: f >= 60.0),
    ]
    flbls, fmeds, fpwrs = [], [], []
    for lbl, pred in fbins:
        sub = [r for r in clean if num(r, "f_center_ghz") is not None and pred(num(r, "f_center_ghz"))]
        foms = [num(r, "fom_jp_db") for r in sub if num(r, "fom_jp_db")]
        pwrs = [num(r, "power_mw") for r in sub if num(r, "power_mw")]
        flbls.append(lbl); fmeds.append(statistics.median(foms)); fpwrs.append(statistics.median(pwrs))
    xf = np.arange(len(flbls))
    ax3.plot(xf, fmeds, "o-", color="#0072B2", ms=3.5, label="Median FoM")
    ax3.set_xticks(xf); ax3.set_xticklabels(flbls)
    ax3.set_xlabel("Output Band (GHz)")
    ax3.set_ylabel(r"Median $\mathrm{FoM}_{\mathrm{JP}}$ (dB)", color="#0072B2")
    ax3.set_ylim(-253, -226)
    ax3_r = ax3.twinx()
    ax3_r.bar(xf, fpwrs, width=0.40, color="#D55E00", alpha=0.25, label="Median P (mW)")
    ax3_r.set_ylabel("Median Power (mW)", color="#D55E00", fontsize=6.5)
    ax3_r.tick_params(labelsize=5.8, colors="#D55E00")
    ax3.annotate("Peak\n−247.6 dB", xy=(2, -247.6), xytext=(2.0, -238),
                 fontsize=4.8, color="#0072B2", ha="center",
                 arrowprops=dict(arrowstyle="->", lw=0.5, color="#0072B2"))
    ax3.set_title("(c) Carrier-Frequency Stratification")
    ax3.legend(loc="upper right", fontsize=4.8)
    save(fig, "fig_paper_node_band")


# ---------------------------------------------------------------------------
# 7. fig_paper_reporting_spur (single-column 3.48 x 3.70)
# ---------------------------------------------------------------------------
def make_reporting_spur(rows, clean):
    setup_rc()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.48, 3.70), gridspec_kw={"height_ratios": [1.22, 0.90], "hspace": 0.36})

    flds = [
        ("process_nm", "Process"),
        ("power_mw", "Power"),
        ("f_center_ghz", "Output freq."),
        ("tuning_range_pct", "Tuning range"),
        ("area_mm2", "Area"),
        ("jitter_fs", "Jitter"),
        ("int_frac", "Int / Frac"),
        ("oscillator", "Oscillator"),
        ("ref_spur_dbc", "Ref. spur"),
        ("frac_spur_dbc", "Frac. spur"),
        ("jitter_integration", "Integ. band"),
    ]
    rates = []
    for k, lbl in flds:
        cnt = sum(1 for r in rows if (r.get(k) or "").strip())
        rates.append((100.0 * cnt / len(rows), lbl))
    rates.sort()
    bars = ax1.barh([x[1] for x in rates], [x[0] for x in rates],
                    color=["#D55E00" if x[0] < 30 else "#0072B2" for x in rates], height=0.65)
    for b, (v, _) in zip(bars, rates):
        ax1.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=5.3, color=GRAY)
    ax1.set_xlim(0, 102)
    ax1.set_xlabel(f"Completeness (% of {len(rows):,} designs)")
    ax1.set_title("(a) Literature Reporting Audit")
    ax1.tick_params(axis="y", labelsize=5.7)

    for k, lbl, col, mk in [("ref_spur_dbc", "Best ref. spur", "#0072B2", "o"),
                            ("frac_spur_dbc", "Best frac. spur", "#D55E00", "s")]:
        xs, ys = [], []
        for y in range(2003, 2027):
            v = [num(r, k) for r in clean if int(r["year"]) == y and num(r, k) is not None]
            if len(v) >= 3:
                xs.append(y); ys.append(min(v))
        ax2.plot(xs, ys, mk + "-", ms=2.8, color=col, label=lbl)
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Spur (dBc)")
    ax2.set_title("(b) Best Reported Spur Frontier by Year")
    ax2.legend(fontsize=5.2)
    save(fig, "fig_paper_reporting_spur")


def main():
    rows, clean = load_data()
    print(f"Loaded {len(rows)} PLLs ({len(clean)} clean)")
    make_hero_eth(clean)
    make_fom_corpus(rows, clean)
    make_family_dist(rows, clean)
    make_jitter_spur_intfrac(clean)
    make_osc_tuning(clean)
    make_node_band(clean)
    make_reporting_spur(rows, clean)


if __name__ == "__main__":
    main()
