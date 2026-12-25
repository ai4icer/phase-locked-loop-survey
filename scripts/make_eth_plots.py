#!/usr/bin/env python3
"""Generate ETH-EECIS/PLL-Survey style comparison plots (SVG + PNG).

Visual language matched 1:1 to https://github.com/ETH-EECIS/PLL-Survey:
  - Power_Jitter.svg : X = Integrated Jitter (fs), Y = Power Consumption (mW), log-log
  - Spur_FOM.svg     : X = FOM (dB), Y = Fractional Spur (dBc), linear-linear
  - Jitter_Spur.svg  : X = Fractional Spur (dBc), Y = Integrated Jitter (fs), linear-log
  - Power_Jitter_2020plus.svg : 2020-2026 zoom matching ETH's density & axis limits

Encodings:
  - Color  : ETH 7-class PhaseDetector-Architecture D3 palette
  - Size   : Active area (Area / 0.005, capped at 2.5 mm^2 -> s=500)
  - Shape  : Power_Jitter: 'o'=Fractional-N, 's'=Integer-N
             Spur_FOM / Jitter_Spur: 'o'=LC, 's'=Ring
  - Fill   : Power_Jitter: filled=LC, hollow=Ring (soft translucent=NR)
  - Highlight: optional user design plotted as hollow red star (s=2500)
"""
import csv
import math
import re
from pathlib import Path

import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data/pll_vco_unified.csv"
FIG_DIR = ROOT / "figures"

SIZE_SCALE = 0.005
AREA_CAP_MM2 = 2.5
UNKNOWN_AREA_SIZE = 18.0

ETH_COLOR_MAP = {
    "TDC-DPLL": "#1f77b4",  # Strong blue
    "BB-DPLL": "#2ca02c",   # Strong green
    "CP-APLL": "#ff7f0e",   # Orange
    "SS-APLL": "#d62728",   # Strong red
    "TDC-MDLL": "#9467bd",  # Purple
    "CP-ILCM": "#8c564b",   # Brown
    "others": "#7f7f7f",    # Gray
}
TYPE_ORDER = list(ETH_COLOR_MAP.keys())


def _setup_rc():
    mpl.rcdefaults()
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["svg.fonttype"] = "none"
    mpl.rcParams["font.family"] = "sans-serif"
    mpl.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]


def num(v):
    if v in (None, "", "-", "nan", "NaN"):
        return None
    try:
        return float(str(v).strip().replace("−", "-"))
    except ValueError:
        return None


def eth_pll_type(r: dict) -> str:
    notes = r.get("notes") or ""
    m = re.search(r"\[ETH-type:\s*([^\]]+)\]", notes)
    if m:
        et = m.group(1).strip()
        if "/" in et:
            return "others"
        return et if et in ETH_COLOR_MAP else "others"

    t = " ".join([
        r.get("title") or "",
        r.get("arch_class") or "",
        r.get("arch_type") or "",
        r.get("arch_technique") or "",
    ]).lower()

    if re.search(r"cascaded|dual-loop|two-stage|multi-loop", t):
        return "others"
    if re.search(r"\bmdll\b|multiplying delay", t):
        return "others" if re.search(r"bang[- ]bang|\bbb\b|bbpd", t) else "TDC-MDLL"
    if re.search(r"injection[- ]lock|\bilcm\b|\bil-pll\b|\bilpll\b", t):
        return "others" if re.search(r"bang[- ]bang|\bbb\b|\bdpll\b|\badpll\b|\btdc\b|sub-?sampling", t) else "CP-ILCM"
    if re.search(r"bang[- ]bang|\bbbpd\b|\bbbpll\b|\bbb-dpll\b", t):
        return "BB-DPLL"
    if re.search(r"sub-?sampling|sampling pll|\bsspll\b|\bspll\b", t):
        return "others" if re.search(r"\bdpll\b|\badpll\b|\bdigital\b", t) else "SS-APLL"
    if re.search(r"\badpll\b|all-digital|digital pll|\bdpll\b|\btdc\b|\bdtc\b", t) or (r.get("arch_class") or "").lower() == "digital":
        return "TDC-DPLL"
    if re.search(r"charge[- ]pump|\bcppll\b|\bpfd\b|analog pll|type-ii|type-i\b|synthesizer|fractional", t) or (r.get("arch_class") or "").lower() == "analog":
        return "CP-APLL"
    return "others"


def short_proc(r: dict) -> str:
    v = (r.get("venue") or "").strip()
    v = {"A-SSCC": "ASSCC", "ESSCIRC": "ESSERC"}.get(v, v)
    y = str(r.get("year") or "")
    yy = y[-2:] if len(y) >= 2 else y
    return f"{v}'{yy}" if v and yy else v


def load_clean_plls(since: int | None = None) -> list[dict]:
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    out = []
    for r in rows:
        if r.get("topic") != "PLL":
            continue
        if r.get("simulated") == "Y":
            continue
        qf = r.get("quality_flag") or ""
        if any(bad in qf for bad in ("dll_not_pll", "non_pll_excluded", "fom_suspect", "excluded")):
            continue
        yr = int(r["year"]) if r.get("year") else 0
        if since is not None and yr < since:
            continue
        out.append(r)
    return out


def _bubble_size(r: dict) -> tuple[float, bool]:
    a = num(r.get("area_mm2"))
    if a is not None and a > 0:
        return max(min(a, AREA_CAP_MM2) / SIZE_SCALE, 10.0), True
    return UNKNOWN_AREA_SIZE, False


def _place_labels(
    ax,
    items,
    x_fn,
    y_fn,
    fontsize=4.2,
    min_dx=0.052,
    min_dy=0.022,
    max_labels=140,
    avoid_boxes=(),
):
    """Place Venue'YY labels in axes-fraction space avoiding collisions and legend zones.
    avoid_boxes: iterable of (fx0, fy0, fx1, fy1) rectangles in axes-fraction coords."""
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    logx = ax.get_xscale() == "log"
    logy = ax.get_yscale() == "log"

    def to_frac(x, y):
        if logx:
            fx = (math.log10(x) - math.log10(xlim[0])) / (math.log10(xlim[1]) - math.log10(xlim[0]))
        else:
            fx = (x - xlim[0]) / (xlim[1] - xlim[0])
        if logy:
            fy = (math.log10(y) - math.log10(ylim[0])) / (math.log10(ylim[1]) - math.log10(ylim[0]))
        else:
            fy = (y - ylim[0]) / (ylim[1] - ylim[0])
        return fx, fy

    placed = []
    for r in items:
        if len(placed) >= max_labels:
            break
        x, y = x_fn(r), y_fn(r)
        if x is None or y is None:
            continue
        if not (xlim[0] <= x <= xlim[1] and ylim[0] <= y <= ylim[1]):
            continue
        fx, fy = to_frac(x, y)
        if fx < 0.08 or fx > 0.99 or fy < 0.03 or fy > 0.97:
            continue
        if any(x0 <= fx <= x1 and y0 <= fy <= y1 for x0, y0, x1, y1 in avoid_boxes):
            continue
        if any(abs(fx - px) < min_dx and abs(fy - py) < min_dy for px, py in placed):
            continue
        ax.text(x, y, short_proc(r), fontsize=fontsize, ha="right", va="bottom", color="#222222", alpha=0.82, zorder=6)
        placed.append((fx, fy))


def _save_both(fig, out_stem: Path):
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_stem.with_suffix(".svg"), format="svg")
    fig.savefig(out_stem.with_suffix(".png"), dpi=220)
    plt.close(fig)
    print(f"wrote {out_stem.with_suffix('.svg').name} + .png")


def plot_power_jitter(
    rows: list[dict],
    out_stem: Path,
    highlight: dict | None = None,
    since: int | None = None,
    xlim=None,
    ylim=None,
):
    _setup_rc()
    fig, ax = plt.subplots(figsize=(6.8, 6.0))

    pts = []
    missing_area = False
    missing_osc = False
    used_colors = set()

    for r in rows:
        p = num(r.get("power_mw"))
        j = num(r.get("jitter_fs"))
        if p is None or j is None or p <= 0 or j <= 0:
            continue
        ptype = eth_pll_type(r)
        col = ETH_COLOR_MAP[ptype]
        used_colors.add(col)
        osc = (r.get("oscillator") or "").strip()
        int_frac = (r.get("int_frac") or "").strip()
        s, has_area = _bubble_size(r)
        if not has_area:
            missing_area = True
        if osc not in ("LC", "Ring"):
            missing_osc = True
        marker = "o" if "Frac" in int_frac else "s"
        if osc == "LC":
            fc, alpha, lw = col, 0.78 if has_area else 0.55, 0.6
        elif osc == "Ring":
            fc, alpha, lw = "none", 0.85 if has_area else 0.65, 1.1
        else:
            fc, alpha, lw = mcolors.to_rgba(col, 0.28), 0.7, 0.75
        pts.append((r, j, p, s, fc, col, marker, alpha, lw))

    # Draw larger bubbles behind smaller ones so dense cores stay readable
    pts.sort(key=lambda x: x[3], reverse=True)
    for r, j, p, s, fc, ec, mk, alpha, lw in pts:
        ax.scatter(j, p, s=s, facecolor=fc, edgecolor=ec, marker=mk, alpha=alpha, linewidth=lw, zorder=3)

    if highlight and highlight.get("jitter") and highlight.get("power"):
        ax.scatter(
            highlight["jitter"], highlight["power"],
            s=2500, edgecolor="red", facecolor="none", linewidth=1.6, marker="*", zorder=10,
        )
        if highlight.get("name"):
            ax.annotate(
                highlight["name"],
                xy=(highlight["jitter"], highlight["power"]),
                xytext=(16, -24), textcoords="offset points",
                fontsize=9, fontweight="bold", color="red", zorder=11,
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="red", alpha=0.90, lw=0.75),
                arrowprops=dict(arrowstyle="-", color="red", lw=0.8, alpha=0.8),
            )

    if xlim is None:
        xlim = (8, 10000) if (since and since >= 2020) else (8, 20000)
    if ylim is None:
        ylim = (0.1, 400) if (since and since >= 2020) else (0.01, 600)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xscale("log")
    ax.set_yscale("log")

    # FoM diagonals (identical formula to ETH-EECIS)
    fom_lines = [-265, -260, -255, -250, -245, -240, -235, -230] if ylim[0] < 0.05 else [-260, -255, -250, -245, -240, -235, -230]
    x_vals = np.logspace(np.log10(xlim[0]), np.log10(xlim[1]), 500)
    for label in fom_lines:
        fom_val = 10 ** ((label + 300) / 10.0)
        y_vals = fom_val / (x_vals ** 2)
        ax.plot(x_vals, y_vals, linestyle="--", color="gray", alpha=0.5, linewidth=0.9, zorder=1, clip_on=True)
        y_label_pos = ylim[0]
        x_label_pos = np.sqrt(fom_val / y_label_pos) * 1.1
        if xlim[0] * 1.25 <= x_label_pos <= xlim[1] * 0.96:
            ax.text(
                x_label_pos, y_label_pos, f"FOM={label}",
                fontsize=9.5, color="gray", alpha=0.85, ha="right", va="bottom", rotation=-60, zorder=2,
            )

    # Overlap-guarded labels: prioritize Pareto frontier + newest papers
    label_pool = sorted(
        [x[0] for x in pts],
        key=lambda r: (
            num(r.get("fom_jp_db")) or 0.0,
            -int(r.get("year") or 0),
        ),
    )
    # Give extra priority to 2023+ and frontier
    frontier = [r for r in label_pool[:35]]
    recent = [r for r in label_pool if int(r.get("year") or 0) >= (2020 if since else 2022) and r not in frontier]
    rest = [r for r in label_pool if r not in frontier and r not in recent]
    _place_labels(
        ax,
        frontier + recent + rest,
        x_fn=lambda r: num(r.get("jitter_fs")),
        y_fn=lambda r: num(r.get("power_mw")),
        fontsize=4.2 if since else 4.0,
        min_dx=0.055,
        min_dy=0.022,
        max_labels=135 if since else 110,
        avoid_boxes=((0.74, 0.64, 1.0, 1.0), (0.0, 0.0, 0.28, 0.36 if missing_osc else 0.28)),
    )

    ax.set_xlabel("Integrated Jitter (fs)", fontsize=16)
    ax.set_ylabel("Power Consumption (mW)", fontsize=16)

    # 3 stacked legends matching ETH-EECIS
    color_legends = [
        Line2D([], [], color="white", marker="o", markersize=9, markerfacecolor=ETH_COLOR_MAP[k], markeredgecolor=ETH_COLOR_MAP[k], label=k)
        for k in TYPE_ORDER if ETH_COLOR_MAP[k] in used_colors
    ]
    l1 = ax.legend(handles=color_legends, title="PLL type", fontsize=9.5, title_fontsize=10, loc="upper right", framealpha=0.92)
    ax.add_artist(l1)

    div_legends = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="k", markeredgecolor="k", label="Fractional-N", markersize=9),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="k", markeredgecolor="k", label="Integer-N", markersize=9),
    ]
    div_y = 0.205 if missing_osc else 0.145
    l2 = ax.legend(handles=div_legends, title=None, fontsize=9.5, loc="lower left", bbox_to_anchor=(0, div_y), framealpha=0.92)
    ax.add_artist(l2)

    osc_legends = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="k", markeredgecolor="k", label="LC", markersize=9),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="none", markeredgecolor="k", markeredgewidth=1.1, label="Ring", markersize=9),
    ]
    if missing_osc:
        osc_legends.append(
            Line2D([0], [0], marker="o", color="w", markerfacecolor=mcolors.to_rgba("k", 0.25), markeredgecolor="k", label="Osc NR", markersize=9)
        )
    ax.legend(handles=osc_legends, title="Oscillator type", fontsize=9.5, title_fontsize=10, loc="lower left", framealpha=0.92)

    n_plotted = len(pts)
    scope_txt = f"{since}–2026" if since else "2003–2026"
    note = f"*Size corresponds to active area ({scope_txt}, n={n_plotted})"
    if missing_area:
        note += "; small fixed marker if area NR"
    fig.text(0.01, 0.008, note, ha="left", fontsize=9.5, alpha=0.72)

    ax.minorticks_on()
    ax.grid(True, which="major", linestyle="--", alpha=0.6, zorder=0)
    ax.grid(True, which="minor", linestyle="--", alpha=0.25, zorder=0)
    fig.tight_layout(rect=(0, 0.032, 1, 1))
    _save_both(fig, out_stem)


def plot_spur_fom(rows: list[dict], out_stem: Path, highlight: dict | None = None):
    _setup_rc()
    fig, ax = plt.subplots(figsize=(6.8, 6.0))

    pts = []
    missing_area = False
    used_colors = set()
    for r in rows:
        sp = num(r.get("frac_spur_dbc"))
        fom = num(r.get("fom_jp_db"))
        if sp is None or fom is None:
            continue
        ptype = eth_pll_type(r)
        col = ETH_COLOR_MAP[ptype]
        used_colors.add(col)
        osc = (r.get("oscillator") or "").strip()
        s, has_area = _bubble_size(r)
        if not has_area:
            missing_area = True
        mk = "s" if osc == "Ring" else ("o" if osc == "LC" else "D")
        pts.append((r, fom, sp, s, col, mk, 0.8 if has_area else 0.55))

    pts.sort(key=lambda x: x[3], reverse=True)
    for r, fom, sp, s, col, mk, alpha in pts:
        ax.scatter(fom, sp, s=s, facecolor=col, edgecolor=col, linewidth=0.5, marker=mk, alpha=alpha, zorder=3)

    if highlight and highlight.get("spur") is not None and highlight.get("fom") is not None:
        ax.scatter(
            highlight["fom"], highlight["spur"],
            s=2500, edgecolor="red", facecolor="none", linewidth=1.6, marker="*", zorder=10,
        )
        if highlight.get("name"):
            ax.annotate(
                highlight["name"],
                xy=(highlight["fom"], highlight["spur"]),
                xytext=(16, -24), textcoords="offset points",
                fontsize=9, fontweight="bold", color="red", zorder=11,
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="red", alpha=0.90, lw=0.75),
                arrowprops=dict(arrowstyle="-", color="red", lw=0.8, alpha=0.8),
            )

    ax.set_xlabel("FOM (dB)", fontsize=16)
    ax.set_ylabel("Fractional Spur (dBc)", fontsize=16)
    # Give small breathing room around data
    foms = [x[1] for x in pts]
    spurs = [x[2] for x in pts]
    if foms:
        ax.set_xlim(min(foms) - 2.5, max(foms) + 3.0)
    if spurs:
        ax.set_ylim(min(spurs) - 3.5, max(spurs) + 4.0)

    # Labels prioritizing frontier (low FoM & low spur) and recent papers
    label_pool = sorted([x[0] for x in pts], key=lambda r: ((num(r.get("fom_jp_db")) or 0) + 0.5 * (num(r.get("frac_spur_dbc")) or 0)))
    _place_labels(
        ax,
        label_pool,
        x_fn=lambda r: num(r.get("fom_jp_db")),
        y_fn=lambda r: num(r.get("frac_spur_dbc")),
        fontsize=5.2,
        min_dx=0.072,
        min_dy=0.028,
        max_labels=85,
        avoid_boxes=((0.0, 0.78, 0.25, 1.0), (0.74, 0.0, 1.0, 0.36)),
    )

    color_legends = [
        Line2D([], [], color="white", marker="o", markersize=9, markerfacecolor=ETH_COLOR_MAP[k], markeredgecolor=ETH_COLOR_MAP[k], label=k)
        for k in TYPE_ORDER if ETH_COLOR_MAP[k] in used_colors
    ]
    l1 = ax.legend(handles=color_legends, title="PLL type", fontsize=9.5, title_fontsize=10, loc="lower right", framealpha=0.92)
    ax.add_artist(l1)

    osc_legends = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="k", label="LC", markersize=9),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="k", label="Ring", markersize=9),
    ]
    if any(x[5] == "D" for x in pts):
        osc_legends.append(Line2D([0], [0], marker="D", color="w", markerfacecolor="k", label="Osc NR", markersize=7.5))
    ax.legend(handles=osc_legends, title="Oscillator type", fontsize=9.5, title_fontsize=10, loc="upper left", framealpha=0.92)

    note = f"*Size corresponds to active area (n={len(pts)} fractional-N PLLs)"
    if missing_area:
        note += "; small fixed marker if area NR"
    fig.text(0.01, 0.008, note, ha="left", fontsize=9.5, alpha=0.72)

    ax.grid(True, linestyle="--", alpha=0.6, zorder=0)
    fig.tight_layout(rect=(0, 0.032, 1, 1))
    _save_both(fig, out_stem)


def plot_jitter_spur(rows: list[dict], out_stem: Path, highlight: dict | None = None):
    _setup_rc()
    fig, ax = plt.subplots(figsize=(6.8, 6.0))

    pts = []
    missing_area = False
    used_colors = set()
    ring_jitters = []
    for r in rows:
        sp = num(r.get("frac_spur_dbc"))
        j = num(r.get("jitter_fs"))
        if sp is None or j is None or j <= 0:
            continue
        ptype = eth_pll_type(r)
        col = ETH_COLOR_MAP[ptype]
        used_colors.add(col)
        osc = (r.get("oscillator") or "").strip()
        if osc == "Ring":
            ring_jitters.append(j)
        s, has_area = _bubble_size(r)
        if not has_area:
            missing_area = True
        mk = "s" if osc == "Ring" else ("o" if osc == "LC" else "D")
        pts.append((r, sp, j, s, col, mk, 0.8 if has_area else 0.55))

    pts.sort(key=lambda x: x[3], reverse=True)
    for r, sp, j, s, col, mk, alpha in pts:
        ax.scatter(sp, j, s=s, facecolor=col, edgecolor=col, linewidth=0.5, marker=mk, alpha=alpha, zorder=3)

    if highlight and highlight.get("spur") is not None and highlight.get("jitter") is not None:
        ax.scatter(
            highlight["spur"], highlight["jitter"],
            s=2500, edgecolor="red", facecolor="none", linewidth=1.6, marker="*", zorder=10,
        )
        if highlight.get("name"):
            ax.annotate(
                highlight["name"],
                xy=(highlight["spur"], highlight["jitter"]),
                xytext=(16, -24), textcoords="offset points",
                fontsize=9, fontweight="bold", color="red", zorder=11,
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="red", alpha=0.90, lw=0.75),
                arrowprops=dict(arrowstyle="-", color="red", lw=0.8, alpha=0.8),
            )

    ax.set_yscale("log")
    ax.set_xlabel("Fractional Spur (dBc)", fontsize=16)
    ax.set_ylabel("Integrated Jitter (fs)", fontsize=16)

    spurs = [x[1] for x in pts]
    jitters = [x[2] for x in pts]
    if spurs:
        ax.set_xlim(min(spurs) - 3.5, max(spurs) + 3.5)
    if jitters:
        ax.set_ylim(min(jitters) * 0.72, max(jitters) * 1.45)

    # Min Ring-Osc Jitter benchmark line (ETH style, placed in open lower-left space)
    if ring_jitters:
        min_j = min(ring_jitters)
        ax.axhline(y=min_j, color="gray", linestyle="--", linewidth=1.1, zorder=2)
        ax.text(
            x=ax.get_xlim()[0] + 1.5,
            y=min_j * 0.90,
            s=f"Min Ring-Osc\nJitter: {min_j:.0f} fs",
            color="gray", fontsize=9.5, ha="left", va="top", zorder=5,
        )

    label_pool = sorted([x[0] for x in pts], key=lambda r: (num(r.get("jitter_fs")) or 1e9))
    _place_labels(
        ax,
        label_pool,
        x_fn=lambda r: num(r.get("frac_spur_dbc")),
        y_fn=lambda r: num(r.get("jitter_fs")),
        fontsize=5.2,
        min_dx=0.072,
        min_dy=0.028,
        max_labels=85,
        avoid_boxes=((0.0, 0.78, 0.25, 1.0), (0.74, 0.64, 1.0, 1.0)),
    )

    color_legends = [
        Line2D([], [], color="white", marker="o", markersize=9, markerfacecolor=ETH_COLOR_MAP[k], markeredgecolor=ETH_COLOR_MAP[k], label=k)
        for k in TYPE_ORDER if ETH_COLOR_MAP[k] in used_colors
    ]
    l1 = ax.legend(handles=color_legends, title="PLL type", fontsize=9.5, title_fontsize=10, loc="upper right", framealpha=0.92)
    ax.add_artist(l1)

    osc_legends = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="k", label="LC", markersize=9),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="k", label="Ring", markersize=9),
    ]
    if any(x[5] == "D" for x in pts):
        osc_legends.append(Line2D([0], [0], marker="D", color="w", markerfacecolor="k", label="Osc NR", markersize=7.5))
    ax.legend(handles=osc_legends, title="Oscillator type", fontsize=9.5, title_fontsize=10, loc="upper left", framealpha=0.92)

    note = f"*Size corresponds to active area (n={len(pts)} fractional-N PLLs)"
    if missing_area:
        note += "; small fixed marker if area NR"
    fig.text(0.01, 0.008, note, ha="left", fontsize=9.5, alpha=0.72)

    ax.grid(True, linestyle="--", alpha=0.6, zorder=0)
    ax.grid(True, which="minor", axis="y", linestyle="--", alpha=0.25, zorder=0)
    fig.tight_layout(rect=(0, 0.032, 1, 1))
    _save_both(fig, out_stem)


def main():
    all_rows = load_clean_plls()
    recent_rows = load_clean_plls(since=2020)
    plot_power_jitter(all_rows, FIG_DIR / "Power_Jitter")
    plot_power_jitter(recent_rows, FIG_DIR / "Power_Jitter_2020plus", since=2020)
    plot_spur_fom(all_rows, FIG_DIR / "Spur_FOM")
    plot_jitter_spur(all_rows, FIG_DIR / "Jitter_Spur")


if __name__ == "__main__":
    main()
