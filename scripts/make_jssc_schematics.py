#!/usr/bin/env python3
"""CAD-grade IEEE JSSC / IEEE Transactions vector circuit schematics & taxonomy.

Generates 6 double-column (7.16 in wide) multi-panel vector SVG plates
(svg.fonttype='path' so Typst embeds lossless vector paths with zero font drift)
plus 300 dpi PNG previews in both paper/ and figures/.

Plates:
  1. fig_taxonomy_noise       (Fig. 1) : Phase-domain model + analytical PSD + 3-axis taxonomy
  2. fig_circuit_cp_sspll     (Fig. 4) : PFD-CPPLL + SSPLL w/ DZ-FLL + slew/capture waveforms
  3. fig_circuit_adpll_bbpll  (Fig. 5) : TDC-ADPLL (segmented DCO) + DTC-assisted BB-DPLL & LMS
  4. fig_circuit_frac_dtc     (Fig. 6) : Frac-N QNC loop + Var-Slope vs ICS-DTC transistor comparison
  5. fig_circuit_reset_cascaded (Fig. 7): ILPLL/ILCM (LC+M_inj) + MDLL (2:1 MUX + sawtooth) + Cascaded
  6. fig_circuit_vco_blocks   (Fig. 10): Class-F2/3 LC VCO + 4-core coupled ring + PLL-XO interface
"""
import math
import shutil
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Arc, Wedge

ROOT = Path(__file__).resolve().parent.parent
PAPER_DIR = ROOT / "paper"
FIG_DIR = ROOT / "figures"

# Domain tints (subtle, print-safe IEEE pastel fills)
BG_ANALOG = "#F4F8FC"
BG_DIG = "#F3F9F4"
BG_CAL = "#FFF8F0"
BG_RESET = "#F8F5FA"
BD_ANALOG = "#6E92B8"
BD_DIG = "#669E73"
BD_CAL = "#C48A47"
BD_RESET = "#8B6BA3"

INK = "#111111"
GRAY = "#5A5A5A"
BLUE = "#005A9C"
RED = "#C0392B"
GREEN = "#1E7B4F"
ORANGE = "#C46B00"
PURPLE = "#6C4A8B"


def setup_rc():
    mpl.rcdefaults()
    mpl.rcParams.update({
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
        "font.family": "serif",
        "font.serif": ["Nimbus Roman", "Liberation Serif", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 6.5,
        "axes.linewidth": 0.65,
        "lines.linewidth": 0.85,
        "text.color": INK,
    })


# ---------------------------------------------------------------------------
# Low-level IEEE JSSC circuit schematic primitives
# ---------------------------------------------------------------------------
def wire(ax, pts, color=INK, lw=0.85, ls="-", arrow=False, arrow_size=5.5, z=3):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if arrow and len(pts) >= 2:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, solid_capstyle="butt", zorder=z)
        ax.annotate(
            "", xy=pts[-1], xytext=pts[-2],
            arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=arrow_size, shrinkA=0, shrinkB=0),
            zorder=z,
        )
    else:
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)


def dot(ax, x, y, r=0.045, color=INK, z=6):
    ax.add_patch(Circle((x, y), r, fc=color, ec=color, lw=0.3, zorder=z))


def bus_slash(ax, x, y, label=None, dx=0.06, dy=0.09, dy_lbl=0.14, fs=5.0, color=INK):
    ax.plot([x - dx, x + dx], [y - dy, y + dy], color=color, lw=0.75, zorder=5)
    if label:
        ax.text(x, y + dy_lbl, label, ha="center", va="bottom", fontsize=fs, color=color, zorder=7)


def domain(ax, x, y, w, h, fc, ec, label=None, lpos="top", fs=5.4, lcolor=None):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.09",
        fc=fc, ec=ec, lw=0.6, ls="--", zorder=0,
    ))
    if label:
        c = lcolor or ec
        if lpos == "top":
            ax.text(x + 0.12, y + h - 0.08, label, ha="left", va="top", fontsize=fs, color=c, style="italic", zorder=1)
        elif lpos == "bottom":
            ax.text(x + w / 2, y + 0.07, label, ha="center", va="bottom", fontsize=fs, color=c, style="italic", zorder=1)
        elif lpos == "topright":
            ax.text(x + w - 0.10, y + h - 0.07, label, ha="right", va="top", fontsize=fs, color=c, style="italic", zorder=1)


def blk(ax, x, y, w, h, label, sub=None, fc="white", ec=INK, lw=0.85, fs=6.2, sub_fs=4.9, r=0.05, z=4):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
        fc=fc, ec=ec, lw=lw, zorder=z,
    ))
    if sub:
        ax.text(x + w / 2, y + h * 0.62, label, ha="center", va="center", fontsize=fs, color=INK, zorder=z + 1)
        ax.text(x + w / 2, y + h * 0.29, sub, ha="center", va="center", fontsize=sub_fs, color=GRAY, style="italic", zorder=z + 1)
    else:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs, color=INK, zorder=z + 1)
    return (x, y, w, h)


def gnd(ax, x, y, s=0.14, lw=0.85):
    wire(ax, [(x, y), (x, y - s * 0.7)], lw=lw)
    ax.plot([x - s, x + s], [y - s * 0.7, y - s * 0.7], color=INK, lw=lw, zorder=4)
    ax.plot([x - s * 0.65, x + s * 0.65], [y - s * 1.15, y - s * 1.15], color=INK, lw=lw, zorder=4)
    ax.plot([x - s * 0.30, x + s * 0.30], [y - s * 1.60, y - s * 1.60], color=INK, lw=lw, zorder=4)


def vdd(ax, x, y, s=0.14, label=r"$V_{DD}$", fs=5.2, lw=0.85):
    wire(ax, [(x, y), (x, y + s * 0.75)], lw=lw)
    ax.plot([x - s * 0.85, x + s * 0.85], [y + s * 0.75, y + s * 0.75], color=INK, lw=lw * 1.15, zorder=4)
    if label:
        ax.text(x, y + s * 1.0, label, ha="center", va="bottom", fontsize=fs, zorder=6)


def resistor(ax, x1, y1, x2, y2, n_peaks=6, amp=0.075, lw=0.85, color=INK, label=None, lpos="top", fs=5.2):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    lead = L * 0.14
    body = L - 2 * lead
    pts = [(x1, y1), (x1 + ux * lead, y1 + uy * lead)]
    for i in range(n_peaks):
        frac = (i + 0.5) / n_peaks
        s = amp if (i % 2 == 0) else -amp
        px = x1 + ux * (lead + frac * body) + nx * s
        py = y1 + uy * (lead + frac * body) + ny * s
        pts.append((px, py))
    pts += [(x2 - ux * lead, y2 - uy * lead), (x2, y2)]
    wire(ax, pts, color=color, lw=lw)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if lpos == "top":
            ax.text(mx, my + amp + 0.06, label, ha="center", va="bottom", fontsize=fs)
        elif lpos == "bottom":
            ax.text(mx, my - amp - 0.06, label, ha="center", va="top", fontsize=fs)
        elif lpos == "left":
            ax.text(mx - amp - 0.05, my, label, ha="right", va="center", fontsize=fs)
        elif lpos == "right":
            ax.text(mx + amp + 0.05, my, label, ha="left", va="center", fontsize=fs)


def capacitor(ax, x1, y1, x2, y2, plate=0.14, gap=0.065, varactor=False, lw=0.9, label=None, lpos="right", fs=5.2):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    p1x, p1y = mx - ux * gap / 2, my - uy * gap / 2
    p2x, p2y = mx + ux * gap / 2, my + uy * gap / 2
    wire(ax, [(x1, y1), (p1x, p1y)], lw=lw)
    wire(ax, [(p2x, p2y), (x2, y2)], lw=lw)
    ax.plot([p1x - nx * plate, p1x + nx * plate], [p1y - ny * plate, p1y + ny * plate], color=INK, lw=lw * 1.15, zorder=4)
    ax.plot([p2x - nx * plate, p2x + nx * plate], [p2y - ny * plate, p2y + ny * plate], color=INK, lw=lw * 1.15, zorder=4)
    if varactor:
        ax.annotate(
            "", xy=(mx + nx * plate * 1.05 + ux * 0.14, my + ny * plate * 1.05 + uy * 0.14),
            xytext=(mx - nx * plate * 1.05 - ux * 0.14, my - ny * plate * 1.05 - uy * 0.14),
            arrowprops=dict(arrowstyle="-|>", lw=0.65, color=INK, mutation_scale=4.5),
            zorder=5,
        )
    if label:
        if lpos == "right":
            ax.text(mx + abs(nx) * plate + 0.06, my, label, ha="left", va="center", fontsize=fs)
        elif lpos == "left":
            ax.text(mx - abs(nx) * plate - 0.06, my, label, ha="right", va="center", fontsize=fs)
        elif lpos == "top":
            ax.text(mx, my + plate + 0.06, label, ha="center", va="bottom", fontsize=fs)
        elif lpos == "bottom":
            ax.text(mx, my - plate - 0.06, label, ha="center", va="top", fontsize=fs)


def inductor(ax, x1, y1, x2, y2, n_turns=4, rad=0.075, side=1, lw=0.9, label=None, lpos="top", fs=5.2):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    ang_base = math.degrees(math.atan2(dy, dx))
    lead = max(0.0, (L - n_turns * 2 * rad) / 2)
    sx, sy = x1 + ux * lead, y1 + uy * lead
    ex, ey = x2 - ux * lead, y2 - uy * lead
    if lead > 0.005:
        wire(ax, [(x1, y1), (sx, sy)], lw=lw)
        wire(ax, [(ex, ey), (x2, y2)], lw=lw)
    ts = np.linspace(0, np.pi, 24)
    nx, ny = -uy * side, ux * side
    for i in range(n_turns):
        cx = sx + ux * (2 * i + 1) * rad
        cy = sy + uy * (2 * i + 1) * rad
        xs = cx - ux * rad * np.cos(ts) + nx * rad * 1.15 * np.sin(ts)
        ys = cy - uy * rad * np.cos(ts) + ny * rad * 1.15 * np.sin(ts)
        ax.plot(xs, ys, color=INK, lw=lw, zorder=4)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        off = rad * 1.5
        if lpos == "top":
            ax.text(mx, my + off, label, ha="center", va="bottom", fontsize=fs)
        elif lpos == "bottom":
            ax.text(mx, my - off, label, ha="center", va="top", fontsize=fs)
        elif lpos == "left":
            ax.text(mx - off, my, label, ha="right", va="center", fontsize=fs)
        elif lpos == "right":
            ax.text(mx + off, my, label, ha="left", va="center", fontsize=fs)


def nmos(ax, cx, cy, s=0.22, flip=False, label=None, lx=0.0, ly=0.0, lha="left", fs=5.0):
    """Draw NMOS centered near (cx, cy). Gate on left (or right if flip).
    Returns dict of pin coords: g, d, s."""
    d_sign = -1 if flip else 1
    gx = cx - d_sign * s * 0.45
    chx = cx - d_sign * s * 0.15
    dx_pin = cx + d_sign * s * 0.55
    # Gate bar & lead
    ax.plot([gx, gx], [cy - s * 0.72, cy + s * 0.72], color=INK, lw=1.0, zorder=4)
    gx_pin = gx - d_sign * s * 0.55
    wire(ax, [(gx_pin, cy), (gx, cy)], lw=0.85)
    # Channel bar
    ax.plot([chx, chx], [cy - s * 0.85, cy + s * 0.85], color=INK, lw=1.1, zorder=4)
    # Drain (top) and source (bottom)
    wire(ax, [(chx, cy + s * 0.62), (dx_pin, cy + s * 0.62), (dx_pin, cy + s * 1.15)], lw=0.85)
    wire(ax, [(chx, cy - s * 0.62), (dx_pin, cy - s * 0.62), (dx_pin, cy - s * 1.15)], lw=0.85)
    # Source arrow pointing outward toward source
    ax.annotate("", xy=(dx_pin - d_sign * 0.01, cy - s * 0.62), xytext=(chx + d_sign * 0.02, cy - s * 0.62),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK, mutation_scale=4.0), zorder=5)
    if label:
        ax.text(cx + lx, cy + ly, label, ha=lha, va="center", fontsize=fs)
    return {"g": (gx_pin, cy), "d": (dx_pin, cy + s * 1.15), "s": (dx_pin, cy - s * 1.15)}


def pmos(ax, cx, cy, s=0.22, flip=False, label=None, lx=0.0, ly=0.0, lha="left", fs=5.0):
    d_sign = -1 if flip else 1
    gx = cx - d_sign * s * 0.45
    chx = cx - d_sign * s * 0.15
    dx_pin = cx + d_sign * s * 0.55
    ax.plot([gx, gx], [cy - s * 0.72, cy + s * 0.72], color=INK, lw=1.0, zorder=4)
    bub_x = gx - d_sign * s * 0.22
    ax.add_patch(Circle((bub_x, cy), s * 0.18, fc="white", ec=INK, lw=0.8, zorder=5))
    gx_pin = gx - d_sign * s * 0.75
    wire(ax, [(gx_pin, cy), (bub_x - d_sign * s * 0.18, cy)], lw=0.85)
    ax.plot([chx, chx], [cy - s * 0.85, cy + s * 0.85], color=INK, lw=1.1, zorder=4)
    wire(ax, [(chx, cy + s * 0.62), (dx_pin, cy + s * 0.62), (dx_pin, cy + s * 1.15)], lw=0.85)
    wire(ax, [(chx, cy - s * 0.62), (dx_pin, cy - s * 0.62), (dx_pin, cy - s * 1.15)], lw=0.85)
    # Source arrow pointing inward from source (top)
    ax.annotate("", xy=(chx + d_sign * 0.02, cy + s * 0.62), xytext=(dx_pin - d_sign * 0.01, cy + s * 0.62),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color=INK, mutation_scale=4.0), zorder=5)
    if label:
        ax.text(cx + lx, cy + ly, label, ha=lha, va="center", fontsize=fs)
    return {"g": (gx_pin, cy), "s": (dx_pin, cy + s * 1.15), "d": (dx_pin, cy - s * 1.15)}


def current_src(ax, cx, cy, r=0.17, direction="down", label=None, lpos="left", fs=5.0):
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=0.85, zorder=4))
    if direction == "down":
        ax.annotate("", xy=(cx, cy - r * 0.72), xytext=(cx, cy + r * 0.72),
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, mutation_scale=4.5), zorder=5)
    else:
        ax.annotate("", xy=(cx, cy + r * 0.72), xytext=(cx, cy - r * 0.72),
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK, mutation_scale=4.5), zorder=5)
    if label:
        if lpos == "left":
            ax.text(cx - r - 0.06, cy, label, ha="right", va="center", fontsize=fs)
        elif lpos == "right":
            ax.text(cx + r + 0.06, cy, label, ha="left", va="center", fontsize=fs)


def switch_h(ax, x1, y, x2, label=None, clk_label=None, fs=5.0):
    xm = (x1 + x2) / 2
    gap = 0.16
    wire(ax, [(x1, y), (xm - gap, y)], lw=0.85)
    wire(ax, [(xm + gap, y), (x2, y)], lw=0.85)
    ax.add_patch(Circle((xm - gap, y), 0.032, fc="white", ec=INK, lw=0.7, zorder=5))
    ax.add_patch(Circle((xm + gap, y), 0.032, fc="white", ec=INK, lw=0.7, zorder=5))
    wire(ax, [(xm - gap + 0.02, y + 0.02), (xm + gap - 0.01, y + 0.16)], lw=0.9)
    if label:
        ax.text(xm, y - 0.12, label, ha="center", va="top", fontsize=fs)
    if clk_label:
        ax.annotate("", xy=(xm, y + 0.09), xytext=(xm, y + 0.36),
                    arrowprops=dict(arrowstyle="-|>", lw=0.65, ls="--", color=BLUE, mutation_scale=4.2), zorder=5)
        ax.text(xm, y + 0.38, clk_label, ha="center", va="bottom", fontsize=fs - 0.3, color=BLUE)


def inverter(ax, cx, cy, w=0.32, h=0.32, bubble=True, label=None, fs=5.0):
    tri = Polygon([(cx - w / 2, cy - h / 2), (cx - w / 2, cy + h / 2), (cx + w / 2, cy)],
                  closed=True, fc="white", ec=INK, lw=0.85, zorder=4)
    ax.add_patch(tri)
    if bubble:
        ax.add_patch(Circle((cx + w / 2 + 0.045, cy), 0.042, fc="white", ec=INK, lw=0.8, zorder=5))
        return (cx - w / 2, cy), (cx + w / 2 + 0.087, cy)
    if label:
        ax.text(cx - w * 0.12, cy, label, ha="center", va="center", fontsize=fs, zorder=5)
    return (cx - w / 2, cy), (cx + w / 2, cy)


def dff(ax, x, y, w=0.46, h=0.46, label="DFF", fs=5.0, clk_tri=True, show_dq=True):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=0.85, zorder=4))
    ax.text(x + w * (0.54 if show_dq else 0.52), y + h * (0.48 if show_dq else 0.52), label, ha="center", va="center", fontsize=fs, zorder=5)
    if show_dq:
        ax.text(x + 0.04, y + h * 0.78, "D", ha="left", va="center", fontsize=3.8, color=GRAY, zorder=5)
        ax.text(x + w - 0.04, y + h * 0.78, "Q", ha="right", va="center", fontsize=3.8, color=GRAY, zorder=5)
    if clk_tri:
        t = Polygon([(x, y + h * 0.16), (x + 0.09, y + h * 0.26), (x, y + h * 0.36)],
                    closed=True, fc="none", ec=INK, lw=0.65, zorder=5)
        ax.add_patch(t)
    return {"d": (x, y + h * 0.72), "clk": (x, y + h * 0.26), "q": (x + w, y + h * 0.72), "rst": (x + w / 2, y)}


def mux2(ax, x, y, w=0.34, h=0.56, fs=4.6):
    poly = Polygon([(x, y), (x, y + h), (x + w, y + h * 0.8), (x + w, y + h * 0.2)],
                   closed=True, fc="white", ec=INK, lw=0.85, zorder=4)
    ax.add_patch(poly)
    ax.text(x + 0.06, y + h * 0.74, "0", ha="left", va="center", fontsize=fs, zorder=5)
    ax.text(x + 0.06, y + h * 0.26, "1", ha="left", va="center", fontsize=fs, zorder=5)
    return {"in0": (x, y + h * 0.74), "in1": (x, y + h * 0.26), "out": (x + w, y + h * 0.5), "sel": (x + w * 0.5, y + h * 0.1)}


def adder(ax, cx, cy, r=0.14, signs=("+", "−"), fs=6.2):
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=0.85, zorder=4))
    ax.text(cx, cy, r"$\Sigma$", ha="center", va="center", fontsize=fs, zorder=5)
    if signs[0]:
        ax.text(cx - r - 0.04, cy + 0.09, signs[0], ha="right", va="center", fontsize=5.0, zorder=5)
    if len(signs) > 1 and signs[1]:
        ax.text(cx + 0.09, cy - r - 0.04, signs[1], ha="left", va="top", fontsize=5.0, zorder=5)


def and_gate(ax, x, y, w=0.34, h=0.30):
    rect_w = w * 0.52
    ax.plot([x, x + rect_w], [y, y], color=INK, lw=0.85, zorder=4)
    ax.plot([x, x + rect_w], [y + h, y + h], color=INK, lw=0.85, zorder=4)
    ax.plot([x, x], [y, y + h], color=INK, lw=0.85, zorder=4)
    ts = np.linspace(-np.pi / 2, np.pi / 2, 24)
    ax.plot(x + rect_w + (w - rect_w) * np.cos(ts), y + h / 2 + (h / 2) * np.sin(ts), color=INK, lw=0.85, zorder=4)
    return {"in1": (x, y + h * 0.72), "in2": (x, y + h * 0.28), "out": (x + w, y + h / 2)}


def save_plate(fig, name: str):
    PAPER_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for d in (PAPER_DIR, FIG_DIR):
        fig.savefig(d / f"{name}.svg", format="svg", bbox_inches="tight", pad_inches=0.04)
        fig.savefig(d / f"{name}.png", dpi=300, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"wrote {name}.svg + .png")


# ===========================================================================
# PLATE 1: fig_taxonomy_noise (Fig. 1)
# ===========================================================================
def make_fig_taxonomy_noise():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.85))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.22, 1.05, 1.25], wspace=0.19)

    # (a) Linearized phase-domain noise & spur model
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 5.2); ax.set_ylim(0, 3.6); ax.axis("off")
    ax.set_title("(a) Linearized Phase-Domain Noise Model", fontsize=6.8, pad=3)

    domain(ax, 0.12, 0.55, 4.96, 2.75, BG_ANALOG, BD_ANALOG, "S-domain small-signal model", fs=4.9)
    # Input ref -> summing junction
    ax.text(0.20, 2.22, r"$\phi_{\mathrm{ref}}$", fontsize=6.0, ha="left", va="center")
    wire(ax, [(0.54, 2.22), (0.98, 2.22)], arrow=True)
    adder(ax, 1.12, 2.22, r=0.14, signs=("+", "−"))
    # Additive PD/TDC/DTC noise
    ax.text(1.12, 2.98, r"$\phi_{\mathrm{PD/TDC}} + \phi_{\mathrm{DTC,INL}}$", fontsize=4.8, ha="center", va="bottom", color=RED)
    wire(ax, [(1.12, 2.95), (1.12, 2.36)], arrow=True, color=RED, lw=0.75)

    wire(ax, [(1.26, 2.22), (1.60, 2.22)], arrow=True)
    blk(ax, 1.60, 1.94, 0.72, 0.56, r"$K_{\mathrm{PD}}$", "PD/SSPD", fs=5.6, sub_fs=3.9)
    wire(ax, [(2.32, 2.22), (2.56, 2.22)], arrow=True)
    blk(ax, 2.56, 1.94, 0.68, 0.56, r"$F(s)$", "LPF/DLF", fs=5.6, sub_fs=3.9)
    wire(ax, [(3.24, 2.22), (3.48, 2.22)], arrow=True)
    blk(ax, 3.48, 1.94, 0.74, 0.56, r"$K_{\mathrm{VCO}}/s$", "Osc.", fs=5.4, sub_fs=3.9)
    wire(ax, [(4.22, 2.22), (4.40, 2.22)], arrow=True)
    adder(ax, 4.54, 2.22, r=0.13, signs=("+", ""))
    ax.text(4.54, 2.95, r"$\phi_{\mathrm{VCO}}$", fontsize=5.3, ha="center", va="bottom", color=BLUE)
    wire(ax, [(4.54, 2.91), (4.54, 2.35)], arrow=True, color=BLUE, lw=0.75)
    wire(ax, [(4.67, 2.22), (5.05, 2.22)], arrow=True)
    ax.text(5.05, 2.34, r"$\phi_{\mathrm{out}}$", fontsize=6.0, ha="right", va="bottom")

    # Feedback path with divider 1/N and DSM quantization
    dot(ax, 4.82, 2.22, r=0.04)
    wire(ax, [(4.82, 2.22), (4.82, 1.15), (3.55, 1.15)], arrow=True)
    blk(ax, 2.68, 0.90, 0.87, 0.50, r"$1/N$", "MMD", fs=5.8, sub_fs=4.4)
    wire(ax, [(2.68, 1.15), (2.28, 1.15)], arrow=True)
    adder(ax, 2.15, 1.15, r=0.12, signs=("", "+"))
    ax.text(2.15, 0.62, r"$\phi_{\Delta\Sigma}[k]$", fontsize=4.9, ha="center", va="top", color=ORANGE)
    wire(ax, [(2.15, 0.66), (2.15, 1.03)], arrow=True, color=ORANGE, lw=0.75)
    wire(ax, [(2.03, 1.15), (1.12, 1.15), (1.12, 2.08)], arrow=True)

    # Compact NTF caption strip
    ax.text(2.6, 0.17, r"$\phi_{\mathrm{out}} = N\cdot H_{\mathrm{LP}}(s)\,(\phi_{\mathrm{ref}}+\phi_{\mathrm{PD}}/K_{\mathrm{PD}})+H_{\mathrm{HP}}(s)\,\phi_{\mathrm{VCO}}$",
            ha="center", va="center", fontsize=4.9, color=INK,
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=GRAY, lw=0.45))

    # (b) Analytical Closed-Loop Phase-Noise PSD
    ax2 = fig.add_subplot(gs[0, 1])
    f = np.logspace(3, 8, 400)
    # Free-running VCO (1/f^3 + 1/f^2)
    s_vco = 10 ** (-10.6) * (1e6 / f) ** 2 * (1 + 2e5 / f)
    # Reference/in-band floor: CPPLL vs SSPLL
    floor_cp = 10 ** (-10.0) * np.ones_like(f)  # N^2 elevated
    floor_ss = 10 ** (-11.3) * np.ones_like(f)  # N^2 removed
    fbw_cp = 4.5e5
    fbw_ss = 2.6e6
    hlp_cp = 1.0 / (1 + (f / fbw_cp) ** 2)
    hhp_cp = 1.0 - hlp_cp
    hlp_ss = 1.0 / (1 + (f / fbw_ss) ** 2)
    hhp_ss = 1.0 - hlp_ss
    psd_cp = 10 * np.log10(floor_cp * hlp_cp + s_vco * hhp_cp)
    psd_ss = 10 * np.log10(floor_ss * hlp_ss + s_vco * hhp_ss)
    psd_vco_db = 10 * np.log10(s_vco)

    ax2.semilogx(f, psd_vco_db, ls=":", color=GRAY, lw=0.85, label="Free-run VCO")
    ax2.semilogx(f, psd_cp, color=ORANGE, lw=1.15, label="CPPLL (narrow BW)")
    ax2.semilogx(f, psd_ss, color=BLUE, lw=1.15, label="SSPLL (wide BW)")
    ax2.fill_between(f, psd_ss, psd_cp, where=(psd_cp > psd_ss), color=BLUE, alpha=0.14)
    # Spur arrows
    ax2.plot([1.2e7, 1.2e7], [-158, -108], color=RED, lw=0.85)
    ax2.text(1.3e7, -107, "Ref spur", fontsize=4.6, color=RED, va="bottom")
    ax2.plot([1.4e6, 1.4e6], [-158, -112], color=PURPLE, lw=0.75, ls="--")
    ax2.annotate("Frac spur", xy=(1.4e6, -114), xytext=(2.8e6, -135),
                 fontsize=4.3, color=PURPLE, ha="left",
                 arrowprops=dict(arrowstyle="->", lw=0.45, color=PURPLE))

    ax2.annotate(r"$\omega_{\mathrm{BW,CP}}$", xy=(fbw_cp, -101), xytext=(9e4, -88),
                 fontsize=4.6, color=ORANGE, arrowprops=dict(arrowstyle="->", lw=0.5, color=ORANGE))
    ax2.annotate(r"$\omega_{\mathrm{BW,SS}}$", xy=(fbw_ss, -114), xytext=(5.5e6, -94),
                 fontsize=4.6, color=BLUE, arrowprops=dict(arrowstyle="->", lw=0.5, color=BLUE))
    ax2.text(3.5e4, -125, r"$\Delta\sigma_{\mathrm{rms}}^2$" + "\nreduced", fontsize=4.6, color=BLUE, ha="center")
    ax2.text(2.2e3, -107, r"$20\log_{10}N$", fontsize=4.3, color=ORANGE, va="top",
             bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.82))

    ax2.set_xlim(1e3, 1e8); ax2.set_ylim(-158, -78)
    ax2.set_xlabel(r"Offset Frequency $\Delta f$ (Hz)", fontsize=6.0, labelpad=2)
    ax2.set_ylabel(r"$\mathcal{L}(\Delta f)$ (dBc/Hz)", fontsize=6.0, labelpad=2)
    ax2.tick_params(labelsize=5.0, direction="in", which="both")
    ax2.grid(True, ls="--", lw=0.35, color="#DDDDDD")
    ax2.legend(loc="lower left", fontsize=4.6, frameon=True, facecolor="white", edgecolor="#CCCCCC")
    ax2.set_title("(b) In-Band Floor & Optimal BW Shift", fontsize=6.8, pad=3)

    # (c) Three-axis physical taxonomy
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_xlim(0, 5.2); ax3.set_ylim(0, 3.6); ax3.axis("off")
    ax3.set_title("(c) Three-Axis Physical Taxonomy (n = 1,195)", fontsize=6.8, pad=3)

    rows = [
        (2.38, 1.00, BG_ANALOG, BD_ANALOG, "I. Slope / Gain-Enhanced Feedback",
         [("CPPLL / Analog", "n=258 | −229.8 dB", "N² noise; uncond. lock"),
          ("SSPLL / D-SSPLL", "n=138 | −248.1 dB", "No N²; narrow lock")]),
        (1.26, 1.00, BG_DIG, BD_DIG, "II. Time-Quantized Digital Loops",
         [("TDC-ADPLL", "n=350 | −237.2 dB", "CMOS portable; Δt-bound"),
          ("BB-DPLL (1-bit)", "n=65  | −240.5 dB", "Low P; limit-cycle")]),
        (0.14, 1.00, BG_RESET, BD_RESET, "III. Phase-Reset, QNC & Multi-Loop",
         [("ILPLL / MDLL", "n=76 / 20 | −243.6 / −241.8", "Reset jitter; spur"),
          ("Frac-N / Cascaded", "n=59 / 42 | −245.6 / −243.5", "DTC-INL; 2-stage")]),
    ]
    for y0, h, fc, ec, head, cards in rows:
        domain(ax3, 0.08, y0, 5.04, h, fc, ec, None)
        ax3.text(0.20, y0 + h - 0.10, head, ha="left", va="top", fontsize=5.2, fontweight="bold", color=ec)
        cw = 2.34
        for j, (t1, t2, t3) in enumerate(cards):
            cx = 0.18 + j * (cw + 0.16)
            ax3.add_patch(FancyBboxPatch((cx, y0 + 0.10), cw, 0.62,
                                         boxstyle="round,pad=0.0,rounding_size=0.05",
                                         fc="white", ec=ec, lw=0.7, zorder=3))
            ax3.text(cx + cw / 2, y0 + 0.56, t1, ha="center", va="center", fontsize=5.1, fontweight="bold", color=INK, zorder=4)
            ax3.text(cx + cw / 2, y0 + 0.37, t2, ha="center", va="center", fontsize=4.4, color=INK, zorder=4)
            ax3.text(cx + cw / 2, y0 + 0.20, t3, ha="center", va="center", fontsize=4.15, color=GRAY, style="italic", zorder=4)

    save_plate(fig, "fig_taxonomy_noise")


# ===========================================================================
# PLATE 2: fig_circuit_cp_sspll (Fig. 4)
# ===========================================================================
def make_fig_circuit_cp_sspll():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.90))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.22, 1.38, 0.88], wspace=0.12)

    # (a) Tri-state PFD-CPPLL circuit
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 5.4); ax.set_ylim(0, 3.6); ax.axis("off")
    ax.set_title("(a) Tri-State PFD-CPPLL Schematic", fontsize=6.8, pad=3)
    domain(ax, 0.10, 0.20, 5.20, 3.15, BG_ANALOG, BD_ANALOG, "Full phase-frequency lock range; N²-multiplied CP noise", lpos="bottom", fs=4.4)

    # PFD: two DFFs + AND reset
    ax.text(0.18, 2.55, r"$f_{\mathrm{REF}}$", fontsize=5.2, ha="left", va="center")
    ax.text(0.18, 1.55, r"$f_{\mathrm{FB}}$", fontsize=5.2, ha="left", va="center")
    u_dff = dff(ax, 0.72, 2.34, 0.44, 0.44, "DFF", fs=4.6)
    d_dff = dff(ax, 0.72, 1.34, 0.44, 0.44, "DFF", fs=4.6)
    wire(ax, [(0.50, 2.55), (0.63, 2.55), (0.63, u_dff["clk"][1]), (u_dff["clk"][0], u_dff["clk"][1])], arrow=True, lw=0.75)
    wire(ax, [(0.50, 1.55), (0.63, 1.55), (0.63, d_dff["clk"][1]), (d_dff["clk"][0], d_dff["clk"][1])], arrow=True, lw=0.75)
    vdd(ax, u_dff["d"][0] - 0.12, u_dff["d"][1] + 0.03, s=0.07, label="1", fs=4.3)
    wire(ax, [(u_dff["d"][0] - 0.12, u_dff["d"][1] + 0.03), u_dff["d"]], lw=0.65)
    vdd(ax, d_dff["d"][0] - 0.12, d_dff["d"][1] + 0.03, s=0.07, label="1", fs=4.3)
    wire(ax, [(d_dff["d"][0] - 0.12, d_dff["d"][1] + 0.03), d_dff["d"]], lw=0.65)
    # AND gate reset
    ag = and_gate(ax, 1.34, 1.90, 0.30, 0.28)
    wire(ax, [u_dff["q"], (1.27, u_dff["q"][1]), (1.27, ag["in1"][1]), ag["in1"]], lw=0.65)
    wire(ax, [d_dff["q"], (1.27, d_dff["q"][1]), (1.27, ag["in2"][1]), ag["in2"]], lw=0.65)
    wire(ax, [ag["out"], (1.72, 2.04), (1.72, 1.18), (0.94, 1.18), u_dff["rst"]], lw=0.6, color=RED)
    dot(ax, 0.94, 1.18, r=0.03, color=RED)
    ax.text(1.33, 1.07, r"$\tau_{\mathrm{rst}}$", fontsize=4.4, color=RED, ha="center")

    # Charge pump (switched I_UP / I_DN)
    cx = 2.40
    vdd(ax, cx, 2.95, s=0.11, label=r"$V_{DD}$", fs=4.8)
    current_src(ax, cx, 2.68, r=0.16, direction="down", label=r"$I_{\mathrm{UP}}$", lpos="left", fs=4.8)
    wire(ax, [(cx, 2.95), (cx, 2.84)], lw=0.85)
    wire(ax, [(cx, 2.52), (cx, 2.38)], lw=0.85)
    # UP switch
    wire(ax, [(cx, 2.38), (cx - 0.10, 2.18)], lw=0.95)
    wire(ax, [(u_dff["q"][0], u_dff["q"][1]), (1.92, u_dff["q"][1]), (1.92, 2.24), (cx - 0.08, 2.24)], ls="--", color=BLUE, lw=0.65)
    ax.text(1.94, 2.74, "UP", fontsize=4.5, color=BLUE)
    # Summing node
    wire(ax, [(cx, 2.18), (cx, 1.88)], lw=0.85)
    dot(ax, cx, 2.02, r=0.04)
    # DN switch
    wire(ax, [(cx, 1.88), (cx - 0.10, 1.68)], lw=0.95)
    wire(ax, [(d_dff["q"][0], d_dff["q"][1]), (1.92, d_dff["q"][1]), (1.92, 1.74), (cx - 0.08, 1.74)], ls="--", color=BLUE, lw=0.65)
    ax.text(1.94, 1.56, "DN", fontsize=4.5, color=BLUE)
    wire(ax, [(cx, 1.68), (cx, 1.54)], lw=0.85)
    current_src(ax, cx, 1.38, r=0.16, direction="down", label=r"$I_{\mathrm{DN}}$", lpos="left", fs=4.8)
    wire(ax, [(cx, 1.22), (cx, 1.08)], lw=0.85)
    gnd(ax, cx, 1.08, s=0.11)
    ax.text(cx + 0.16, 2.40, r"$\Delta I_{\mathrm{CP}}$", fontsize=4.3, color=RED)

    # Passive loop filter R1-C1 || C2
    wire(ax, [(cx, 2.02), (3.62, 2.02)], arrow=False, lw=0.85)
    dot(ax, 2.95, 2.02, r=0.04)
    dot(ax, 3.38, 2.02, r=0.04)
    resistor(ax, 2.95, 2.02, 2.95, 1.52, n_peaks=5, amp=0.06, label=r"$R_1$", lpos="left", fs=4.7)
    capacitor(ax, 2.95, 1.52, 2.95, 1.12, plate=0.11, gap=0.055, label=r"$C_1$", lpos="left", fs=4.7)
    gnd(ax, 2.95, 1.12, s=0.10)
    capacitor(ax, 3.38, 2.02, 3.38, 1.12, plate=0.11, gap=0.055, label=r"$C_2$", lpos="right", fs=4.7)
    gnd(ax, 3.38, 1.12, s=0.10)
    ax.text(3.60, 2.13, r"$V_{\mathrm{ctrl}}$", fontsize=4.9, ha="center")

    # VCO & feedback divider
    blk(ax, 3.92, 1.72, 0.78, 0.62, "VCO", r"$K_{\mathrm{VCO}}/s$", fs=5.8, sub_fs=4.5)
    wire(ax, [(3.62, 2.02), (3.92, 2.02)], arrow=True)
    wire(ax, [(4.70, 2.02), (5.20, 2.02)], arrow=True)
    ax.text(5.16, 2.14, r"$f_{\mathrm{OUT}}$", fontsize=5.1, ha="right")
    dot(ax, 4.94, 2.02, r=0.04)
    wire(ax, [(4.94, 2.02), (4.94, 0.68), (3.45, 0.68)], arrow=True)
    blk(ax, 2.60, 0.48, 0.85, 0.40, r"$\div N$", "prescaler", fs=5.5, sub_fs=4.2)
    wire(ax, [(2.60, 0.68), (0.35, 0.68), (0.35, 1.55), (0.50, 1.55)], arrow=False)

    # (b) Sub-Sampling PLL + Dead-Zone FLL
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 6.2); ax2.set_ylim(0, 3.6); ax2.axis("off")
    ax2.set_title("(b) Sub-Sampling PLL (SSPLL) w/ Dead-Zone FLL", fontsize=6.8, pad=3)

    domain(ax2, 0.10, 1.50, 6.00, 1.85, BG_ANALOG, BD_ANALOG, "Main SS-path (NO divider → zero N² PD/CP noise)", lpos="top", fs=4.5)
    domain(ax2, 0.10, 0.18, 6.00, 1.18, BG_CAL, BD_CAL, "Auxiliary frequency-locked loop (DZ-FLL)", lpos="bottom", fs=4.4)

    # Sampler switch S_samp + C_samp
    ax2.text(0.20, 2.62, r"$f_{\mathrm{REF}}$", fontsize=5.1, color=BLUE, va="center")
    switch_h(ax2, 0.88, 2.18, 1.84, label=r"$S_{\mathrm{samp}}$ (+dummy)", clk_label=r"$f_{\mathrm{REF}}$", fs=4.4)
    wire(ax2, [(0.88, 2.18), (0.45, 2.18), (0.45, 1.66), (5.68, 1.66), (5.68, 2.18)], lw=0.8)
    dot(ax2, 5.68, 2.18, r=0.04)
    dot(ax2, 2.02, 2.18, r=0.04)
    capacitor(ax2, 2.02, 2.18, 2.02, 1.72, plate=0.11, gap=0.05, label=r"$C_{\mathrm{samp}}$", lpos="right", fs=4.4)
    gnd(ax2, 2.02, 1.72, s=0.08)

    # Gm + Pulser switch
    wire(ax2, [(2.02, 2.18), (2.42, 2.18)], arrow=True)
    tri = Polygon([(2.42, 1.94), (2.42, 2.42), (2.90, 2.18)], closed=True, fc="white", ec=INK, lw=0.85, zorder=4)
    ax2.add_patch(tri)
    ax2.text(2.58, 2.18, r"$G_m$", ha="center", va="center", fontsize=5.0, zorder=5)
    switch_h(ax2, 2.90, 2.18, 3.60, label=r"Pulser ($\tau_p$)", clk_label=r"$\mathrm{PUL}$", fs=4.2)

    # Passive LPF
    wire(ax2, [(3.60, 2.18), (4.58, 2.18)], lw=0.85)
    dot(ax2, 3.88, 2.18, r=0.04)
    dot(ax2, 4.30, 2.18, r=0.04)
    resistor(ax2, 3.88, 2.18, 3.88, 1.88, n_peaks=4, amp=0.05, label=r"$R_1$", lpos="left", fs=4.2)
    capacitor(ax2, 3.88, 1.88, 3.88, 1.66, plate=0.09, gap=0.045)
    capacitor(ax2, 4.30, 2.18, 4.30, 1.66, plate=0.09, gap=0.045, label=r"$C_2$", lpos="left", fs=4.2)
    ax2.text(4.52, 2.30, r"$V_{\mathrm{ctrl}}$", fontsize=4.5, ha="center")

    # VCO
    blk(ax2, 4.62, 1.90, 0.80, 0.56, "LC VCO", r"$K_{\mathrm{VCO}}/s$", fs=5.4, sub_fs=4.2)
    wire(ax2, [(5.42, 2.18), (5.98, 2.18)], arrow=True)
    ax2.text(5.96, 2.30, r"$f_{\mathrm{OUT}}$", fontsize=5.0, ha="right")

    # Dead-zone FLL path below
    wire(ax2, [(5.68, 1.66), (5.68, 0.78), (4.92, 0.78)], arrow=True, color=ORANGE)
    blk(ax2, 4.18, 0.56, 0.74, 0.44, r"$\div N$", "FLL div", fs=5.1, sub_fs=4.0, ec=ORANGE)
    wire(ax2, [(4.18, 0.78), (3.55, 0.78)], arrow=True, color=ORANGE)
    blk(ax2, 2.35, 0.54, 1.20, 0.48, "DZ-PFD", r"$\pm\Delta\phi_{\mathrm{DZ}}$", fs=5.0, sub_fs=4.0, ec=ORANGE)
    wire(ax2, [(0.62, 2.48), (0.62, 0.45), (2.95, 0.45), (2.95, 0.54)], arrow=True, color=ORANGE, lw=0.65)
    wire(ax2, [(2.35, 0.78), (1.92, 0.78)], arrow=True, color=ORANGE)
    blk(ax2, 1.22, 0.56, 0.70, 0.44, r"$\mathrm{CP}_{\mathrm{aux}}$", "off in lock", fs=4.9, sub_fs=3.8, ec=ORANGE)
    wire(ax2, [(1.22, 0.78), (0.95, 0.78), (0.95, 1.42), (4.42, 1.42), (4.42, 2.18)], arrow=True, color=ORANGE, lw=0.7)
    dot(ax2, 4.42, 2.18, r=0.04, color=ORANGE)

    # (c) Slew-rate gain & capture window waveform
    ax3 = fig.add_subplot(gs[0, 2])
    th = np.linspace(-np.pi, np.pi, 300)
    v_vco = np.sin(th)
    ax3.axvspan(-np.pi / 2, np.pi / 2, color=BLUE, alpha=0.09, label=r"Linear $\pm T_{\mathrm{VCO}}/4$")
    ax3.axvspan(-np.pi, -np.pi * 0.72, color=ORANGE, alpha=0.14, label="DZ-FLL active")
    ax3.axvspan(np.pi * 0.72, np.pi, color=ORANGE, alpha=0.14)
    ax3.plot(th, v_vco, color=INK, lw=1.15, label=r"$V_{\mathrm{VCO}}(t)$")
    # Tangent line at zero crossing showing K_SSPD
    t_lin = np.linspace(-0.85, 0.85, 50)
    ax3.plot(t_lin, t_lin, color=RED, ls="--", lw=0.95)
    ax3.text(-0.42, 1.12, r"$K_{\mathrm{SSPD}} = A_{\mathrm{VCO}}\omega_{\mathrm{VCO}}$", fontsize=4.5, color=RED, ha="center",
             bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88))
    ax3.axhline(0, color=GRAY, lw=0.45, ls=":")
    ax3.axvline(0, color=GRAY, lw=0.45, ls=":")
    ax3.set_xlim(-np.pi, np.pi); ax3.set_ylim(-1.25, 1.40)
    ax3.set_xticks([-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi])
    ax3.set_xticklabels([r"$-\pi$", r"$-\frac{\pi}{2}$", "0", r"$\frac{\pi}{2}$", r"$\pi$"], fontsize=5.0)
    ax3.set_yticks([-1, 0, 1])
    ax3.tick_params(labelsize=5.0, direction="in")
    ax3.set_xlabel(r"Sampling Phase Error $\Delta\phi$ (rad)", fontsize=5.7, labelpad=2)
    ax3.set_ylabel("Normalized Output", fontsize=5.7, labelpad=1)
    ax3.legend(loc="lower right", fontsize=4.3, frameon=True, facecolor="white", edgecolor="#CCCCCC")
    ax3.set_title("(c) SSPD Slope & Lock Window", fontsize=6.8, pad=3)

    save_plate(fig, "fig_circuit_cp_sspll")


# ===========================================================================
# PLATE 3: fig_circuit_adpll_bbpll (Fig. 5)
# ===========================================================================
def make_fig_circuit_adpll_bbpll():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.90))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.15], wspace=0.11)

    # (a) Multi-bit TDC-ADPLL
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 6.2); ax.set_ylim(0, 3.8); ax.axis("off")
    ax.set_title("(a) Multi-Bit TDC-ADPLL w/ Segmented DCO", fontsize=6.8, pad=3)
    domain(ax, 0.08, 0.25, 6.04, 3.30, BG_DIG, BD_DIG, "All-digital loop: CMOS-portable, DTC/TDC-resolution limited", lpos="bottom", fs=4.5)

    # Top phase accumulator (FCW)
    ax.text(0.20, 2.95, "FCW", fontsize=5.2, fontweight="bold", va="center")
    wire(ax, [(0.62, 2.95), (1.02, 2.95)], arrow=True)
    blk(ax, 1.02, 2.71, 0.90, 0.48, r"$\Sigma$", "ref. accum.", fs=6.2, sub_fs=4.2)
    wire(ax, [(1.92, 2.95), (2.40, 2.95), (2.40, 2.24)], arrow=True)
    bus_slash(ax, 2.15, 2.95, "B", fs=4.4)
    adder(ax, 2.40, 2.10, r=0.14, signs=("+", "−"))

    # TDC inverter chain + DFF array
    domain(ax, 0.22, 1.15, 1.88, 1.38, "#FFFFFF", BD_DIG, r"TDC ($\Delta t_{\mathrm{TDC}}$)", lpos="top", fs=4.4)
    ax.text(0.25, 2.02, r"$f_{\mathrm{CKV}}$", fontsize=4.6, va="center")
    x_inv = 0.56
    for i in range(3):
        pin_in, pin_out = inverter(ax, x_inv + 0.16, 2.02, w=0.22, h=0.22, bubble=True)
        if i == 0:
            wire(ax, [(0.48, 2.02), pin_in], lw=0.7)
        else:
            wire(ax, [(x_inv - 0.10, 2.02), pin_in], lw=0.7)
        dot(ax, pin_out[0] + 0.04, 2.02, r=0.025)
        wire(ax, [(pin_out[0] + 0.04, 2.02), (pin_out[0] + 0.04, 1.72)], lw=0.6)
        dff(ax, pin_out[0] - 0.09, 1.32, 0.28, 0.36, "FF", fs=3.8, clk_tri=True, show_dq=False)
        x_inv += 0.46
    ax.text(1.18, 1.21, r"$f_{\mathrm{REF}}$ latches", fontsize=4.0, ha="center", color=BLUE)
    wire(ax, [(2.10, 1.50), (2.40, 1.50), (2.40, 1.96)], arrow=True)
    bus_slash(ax, 2.25, 1.50, r"$\phi_{\mathrm{err}}$", fs=4.2, dy_lbl=0.11)

    # Digital PI Loop Filter
    domain(ax, 2.72, 1.35, 1.52, 1.65, "#FFFFFF", BD_DIG, r"Digital PI Filter", lpos="top", fs=4.3)
    wire(ax, [(2.54, 2.10), (2.82, 2.10)], arrow=True)
    dot(ax, 2.84, 2.10, r=0.035)
    wire(ax, [(2.84, 2.10), (2.84, 2.48), (3.00, 2.48)], arrow=True)
    blk(ax, 3.00, 2.28, 0.48, 0.40, r"$\alpha$", "prop.", fs=5.4, sub_fs=3.8)
    wire(ax, [(2.84, 2.10), (2.84, 1.72), (3.00, 1.72)], arrow=True)
    blk(ax, 3.00, 1.52, 0.72, 0.40, r"$\frac{\beta}{1-z^{-1}}$", None, fs=5.2)
    wire(ax, [(3.48, 2.48), (3.96, 2.48), (3.96, 2.24)], arrow=True)
    wire(ax, [(3.72, 1.72), (3.96, 1.72), (3.96, 1.96)], arrow=True)
    adder(ax, 3.96, 2.10, r=0.13, signs=("", "+"))
    wire(ax, [(4.09, 2.10), (4.50, 2.10)], arrow=True)
    bus_slash(ax, 4.30, 2.10, "OTW", fs=4.1, dy_lbl=0.12)

    # Segmented DCO with switched-cap banks
    domain(ax, 4.50, 1.15, 1.48, 1.85, BG_ANALOG, BD_ANALOG, "Segmented DCO", lpos="top", fs=4.4)
    inductor(ax, 4.72, 2.52, 5.72, 2.52, n_turns=4, rad=0.065, label=r"$L_{\mathrm{tank}}$", lpos="top", fs=4.4)
    wire(ax, [(4.72, 2.52), (4.72, 2.08)], lw=0.75)
    wire(ax, [(5.72, 2.52), (5.72, 2.08)], lw=0.75)
    capacitor(ax, 4.72, 2.10, 5.72, 2.10, plate=0.10, gap=0.05, varactor=True, label=r"$C_{\mathrm{PVT}}$", lpos="bottom", fs=4.1)
    blk(ax, 4.64, 1.32, 0.56, 0.42, r"$C_{\mathrm{ACQ}}$", "med.", fs=4.5, sub_fs=3.6)
    blk(ax, 5.30, 1.32, 0.56, 0.42, r"$C_{\mathrm{TRK}}$", r"+$\Sigma\Delta$", fs=4.5, sub_fs=3.6)
    # Output + integer counter feedback
    wire(ax, [(5.98, 2.10), (6.10, 2.10)], arrow=True)
    wire(ax, [(5.98, 2.10), (5.98, 0.72), (3.68, 0.72)], arrow=True)
    blk(ax, 2.66, 0.52, 1.02, 0.40, r"Counter $R_v$", "int. phase", fs=4.7, sub_fs=3.8)
    wire(ax, [(2.66, 0.72), (1.16, 0.72), (1.16, 1.15)], arrow=True)

    # (b) DTC-assisted 1-bit BB-DPLL + LMS + inset transfer curve
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 6.6); ax2.set_ylim(0, 3.8); ax2.axis("off")
    ax2.set_title("(b) DTC-Assisted 1-Bit BB-DPLL & Background LMS", fontsize=6.8, pad=3)

    domain(ax2, 0.08, 1.50, 6.44, 2.05, BG_DIG, BD_DIG, "Main phase loop (sub-50 fs @ ~10–18 mW)", lpos="top", fs=4.4)
    domain(ax2, 0.08, 0.22, 4.25, 1.12, BG_CAL, BD_CAL, "Background LMS gain & DTC-INL correlator", lpos="bottom", fs=4.3)

    ax2.text(0.18, 2.62, r"$f_{\mathrm{REF}}$", fontsize=5.0, va="center")
    wire(ax2, [(0.55, 2.62), (0.80, 2.62)], arrow=True)
    blk(ax2, 0.80, 2.34, 0.88, 0.56, "DTC", "remove QE", fs=5.4, sub_fs=4.1, ec=ORANGE)
    wire(ax2, [(1.68, 2.62), (2.06, 2.62)], arrow=True)
    # 1-bit BBPD (DFF symbol)
    bb = dff(ax2, 2.06, 2.36, 0.60, 0.52, "BBPD\n1-bit", fs=4.4, show_dq=False)
    ax2.text(2.36, 2.95, r"$\mathrm{sign}(\Delta t)$", fontsize=4.3, ha="center", color=BLUE)
    wire(ax2, [(2.66, bb["q"][1]), (3.08, bb["q"][1])], arrow=True)
    ax2.text(2.87, 2.86, r"$e_{\mathrm{BB}}[k]$", fontsize=4.2, ha="center", color=BLUE)
    blk(ax2, 3.08, 2.34, 0.92, 0.56, "DLF", r"$\alpha + \frac{\beta}{1-z^{-1}}$", fs=5.2, sub_fs=4.3)
    wire(ax2, [(4.00, 2.62), (4.42, 2.62)], arrow=True)
    blk(ax2, 4.42, 2.34, 0.94, 0.56, "LC DCO", "2-pt mod.", fs=5.2, sub_fs=4.1, fc=BG_ANALOG, ec=BD_ANALOG)
    wire(ax2, [(5.36, 2.62), (6.42, 2.62)], arrow=True)
    ax2.text(6.38, 2.74, r"$f_{\mathrm{OUT}}$", fontsize=5.0, ha="right")

    # MMD feedback
    dot(ax2, 6.00, 2.62, r=0.04)
    wire(ax2, [(6.00, 2.62), (6.00, 1.84), (4.06, 1.84)], arrow=True)
    blk(ax2, 3.12, 1.62, 0.94, 0.44, r"MMD $\div(N+n)$", r"MASH $\Sigma\Delta$", fs=4.6, sub_fs=3.9)
    wire(ax2, [(3.12, 1.84), (1.88, 1.84), (1.88, bb["clk"][1]), bb["clk"]], arrow=True)

    # LMS correlator feeding DTC gain / pre-distortion
    wire(ax2, [(2.86, bb["q"][1]), (2.86, 0.85), (2.48, 0.85)], arrow=True, color=ORANGE, lw=0.75)
    dot(ax2, 2.86, bb["q"][1], r=0.035, color=ORANGE)
    blk(ax2, 1.72, 0.62, 0.76, 0.46, r"$\times$", r"$e_{\mathrm{BB}}\cdot q[k]$", fs=5.8, sub_fs=4.0, ec=ORANGE)
    wire(ax2, [(1.72, 0.85), (1.42, 0.85)], arrow=True, color=ORANGE, lw=0.75)
    blk(ax2, 0.72, 0.62, 0.70, 0.46, r"$\mu\Sigma$", "LMS acc.", fs=5.1, sub_fs=3.9, ec=ORANGE)
    wire(ax2, [(1.07, 1.08), (1.07, 2.34)], arrow=True, color=ORANGE, lw=0.75)
    ax2.text(1.13, 1.44, r"$K_{\mathrm{DTC}},\,\mathrm{INL}$", fontsize=4.0, color=ORANGE, ha="left")
    wire(ax2, [(3.59, 1.62), (3.59, 0.85), (2.48, 0.85)], arrow=False, color=ORANGE, ls="--", lw=0.65)
    ax2.text(3.65, 1.18, r"$q[k]$", fontsize=4.2, color=ORANGE)

    # Inset BBPD transfer characteristic (neatly below MMD, inside bottom-right)
    iax = ax2.inset_axes([0.68, 0.06, 0.29, 0.27])
    x = np.linspace(-3, 3, 200)
    iax.step(x, np.sign(x), where="mid", color=GRAY, lw=0.75, ls="--", label="ideal")
    iax.plot(x, np.vectorize(math.erf)(x / 1.1), color=BLUE, lw=1.05, label=r"$E[\mathrm{BBPD}]$")
    iax.axhline(0, color="#BBBBBB", lw=0.4); iax.axvline(0, color="#BBBBBB", lw=0.4)
    iax.set_xlim(-3, 3); iax.set_ylim(-1.3, 1.3)
    iax.set_xticks([]); iax.set_yticks([])
    iax.set_title(r"$K_{\mathrm{BB}}=\sqrt{2/\pi}/\sigma_{\Delta t}$", fontsize=3.8, pad=1.5, color=BLUE)
    iax.text(0.06, 0.84, "+1", transform=iax.transAxes, fontsize=3.6)
    iax.text(0.06, 0.10, "−1", transform=iax.transAxes, fontsize=3.6)

    save_plate(fig, "fig_circuit_adpll_bbpll")


# ===========================================================================
# PLATE 4: fig_circuit_frac_dtc (Fig. 6)
# ===========================================================================
def make_fig_circuit_frac_dtc():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.80))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.18, 0.92, 0.98], wspace=0.14)

    # (a) Fractional-N QNC loop
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 5.4); ax.set_ylim(0, 3.5); ax.axis("off")
    ax.set_title("(a) Fractional-N Time-Domain QNC Loop", fontsize=6.8, pad=3)
    domain(ax, 0.08, 0.25, 5.24, 3.00, BG_CAL, BD_CAL, "Quantization-error cancellation before PD", lpos="bottom", fs=4.4)

    ax.text(0.18, 2.52, r"$f_{\mathrm{REF}}$", fontsize=5.1, va="center")
    wire(ax, [(0.56, 2.52), (0.85, 2.52)], arrow=True)
    blk(ax, 0.85, 2.26, 0.86, 0.52, "DTC", r"$D_{\mathrm{code}}$", fs=5.5, sub_fs=4.3, ec=ORANGE)
    wire(ax, [(1.71, 2.52), (2.06, 2.52)], arrow=True)
    blk(ax, 2.06, 2.26, 1.00, 0.52, "PD / SSPD", "low noise", fs=5.2, sub_fs=4.1)
    wire(ax, [(3.06, 2.52), (3.42, 2.52)], arrow=True)
    blk(ax, 3.42, 2.26, 0.78, 0.52, "LPF/DLF", None, fs=5.0)
    wire(ax, [(4.20, 2.52), (4.48, 2.52)], arrow=True)
    blk(ax, 4.48, 2.26, 0.72, 0.52, "VCO", None, fs=5.2)

    # MMD & DSM
    dot(ax, 4.84, 2.26, r=0.038)
    wire(ax, [(4.84, 2.26), (4.84, 1.62), (4.06, 1.62)], arrow=True)
    blk(ax, 3.12, 1.38, 0.94, 0.48, r"MMD", r"$\div(N+n[k])$", fs=5.0, sub_fs=4.0)
    wire(ax, [(3.12, 1.62), (2.56, 1.62), (2.56, 2.26)], arrow=True)
    blk(ax, 3.12, 0.70, 0.94, 0.48, r"$\Sigma\Delta$ Mod.", "MASH 1-1-1", fs=4.9, sub_fs=3.9, fc=BG_DIG, ec=BD_DIG)
    ax.text(4.65, 0.94, r"$\alpha_{\mathrm{FCW}}$", fontsize=4.8, ha="center", va="center")
    wire(ax, [(4.35, 0.94), (4.06, 0.94)], arrow=True, color=GREEN)
    wire(ax, [(3.59, 1.18), (3.59, 1.38)], arrow=True, color=GREEN)
    ax.text(3.75, 1.27, r"$n[k]$", fontsize=4.2, color=GREEN)
    wire(ax, [(3.12, 0.94), (2.38, 0.94)], arrow=True, color=ORANGE)
    blk(ax, 1.56, 0.70, 0.82, 0.48, r"$\Sigma e[k]$", "QE accum.", fs=4.9, sub_fs=3.9, fc=BG_DIG, ec=BD_DIG)
    wire(ax, [(1.56, 0.94), (1.28, 0.94), (1.28, 1.36)], arrow=True, color=ORANGE)
    blk(ax, 0.68, 1.36, 1.20, 0.46, "INL Pre-Distort", "LUT / poly + LMS", fs=4.4, sub_fs=3.8, ec=ORANGE)
    wire(ax, [(1.28, 1.82), (1.28, 2.26)], arrow=True, color=ORANGE)

    # (b) Variable-Slope Switched-Cap DTC
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 4.2); ax2.set_ylim(0, 3.5); ax2.axis("off")
    ax2.set_title("(b) Variable-Slope SC-DTC", fontsize=6.8, pad=3)
    domain(ax2, 0.10, 0.18, 4.00, 3.12, BG_ANALOG, BD_ANALOG, "Code-dependent slew (VDD & INL sensitive)", lpos="bottom", fs=4.0)

    # Inverter stage (upper zone y=1.55..3.10)
    ax2.text(0.22, 2.52, "IN", fontsize=4.9, va="center")
    p_in, p_out = inverter(ax2, 0.90, 2.52, w=0.48, h=0.44, bubble=True)
    wire(ax2, [(0.45, 2.52), p_in], lw=0.85)
    wire(ax2, [p_out, (3.55, 2.52)], arrow=True)
    ax2.text(3.60, 2.52, "OUT", fontsize=4.7, va="center")
    # Switched capacitor bank to GND
    for idx, xc in enumerate([1.70, 2.24, 2.78]):
        dot(ax2, xc, 2.52, r=0.036)
        capacitor(ax2, xc, 2.52, xc, 1.98, plate=0.09, gap=0.045, label=f"$2^{idx}C$" if idx < 2 else r"$2^kC$", lpos="right", fs=3.9)
        wire(ax2, [(xc, 1.98), (xc - 0.09, 1.78)], lw=0.8)
        ax2.add_patch(Circle((xc, 1.98), 0.025, fc="white", ec=INK, lw=0.6, zorder=5))
        ax2.add_patch(Circle((xc, 1.76), 0.025, fc="white", ec=INK, lw=0.6, zorder=5))
        gnd(ax2, xc, 1.76, s=0.075)
    # Ramp plot cleanly below circuit (zero overlap!)
    iax = ax2.inset_axes([0.16, 0.14, 0.68, 0.25])
    t = np.linspace(0, 1, 80)
    for k, c in [(2.2, BLUE), (4.0, ORANGE), (7.0, RED)]:
        iax.plot(t, 1 - np.exp(-k * t), color=c, lw=0.95)
    iax.axhline(0.5, color=GRAY, ls="--", lw=0.5)
    iax.set_xticks([]); iax.set_yticks([])
    iax.set_title(r"Code-dependent $dV/dt \rightarrow$ INL", fontsize=4.1, pad=1.5, color=RED)

    # (c) Constant-Slope / ICS Ramp DTC
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_xlim(0, 4.4); ax3.set_ylim(0, 3.5); ax3.axis("off")
    ax3.set_title("(c) Constant-Slope / ICS-DTC", fontsize=6.8, pad=3)
    domain(ax3, 0.10, 0.18, 4.20, 3.12, BG_DIG, BD_DIG, "Code-invariant dV/dt (INL < 0.05%)", lpos="bottom", fs=4.0)

    # Constant current source + precharge switch + C0 + V_DAC + comparator (upper zone)
    cx = 1.62
    vdd(ax3, cx, 3.06, s=0.08, label=r"$V_{DD}$", fs=4.3)
    current_src(ax3, cx, 2.76, r=0.14, direction="down", label=r"$I_{\mathrm{ramp}}$", lpos="right", fs=4.3)
    wire(ax3, [(cx, 3.06), (cx, 2.90)], lw=0.8)
    wire(ax3, [(cx, 2.62), (cx, 2.34)], lw=0.8)
    dot(ax3, cx, 2.38, r=0.036)
    switch_h(ax3, 0.78, 2.38, 1.60, label="RST", clk_label="IN", fs=3.9)
    ax3.text(0.18, 2.38, r"$V_{\mathrm{DAC}}[D]$", fontsize=3.9, va="center", color=ORANGE)
    capacitor(ax3, cx, 2.34, cx, 1.80, plate=0.10, gap=0.045, label=r"$C_0$", lpos="left", fs=4.3)
    gnd(ax3, cx, 1.80, s=0.075)
    wire(ax3, [(cx, 2.38), (2.48, 2.38)], lw=0.8)
    comp = Polygon([(2.48, 2.04), (2.48, 2.54), (2.98, 2.29)], closed=True, fc="white", ec=INK, lw=0.85, zorder=4)
    ax3.add_patch(comp)
    ax3.text(2.54, 2.38, "+", fontsize=4.6, va="center", zorder=5)
    ax3.text(2.54, 2.18, "−", fontsize=4.6, va="center", zorder=5)
    ax3.text(2.06, 2.08, r"$V_{\mathrm{th}}$", fontsize=4.2, color=BLUE)
    wire(ax3, [(2.28, 2.18), (2.48, 2.18)], lw=0.75, color=BLUE)
    wire(ax3, [(2.98, 2.29), (3.55, 2.29)], arrow=True)
    ax3.text(3.60, 2.29, "OUT", fontsize=4.7, va="center")
    # Parallel linear ramp cleanly below circuit (zero overlap!)
    iax2 = ax3.inset_axes([0.16, 0.14, 0.68, 0.25])
    t = np.linspace(0, 1, 50)
    for y0, c in [(0.05, BLUE), (0.22, GREEN), (0.39, ORANGE)]:
        iax2.plot(t, np.clip(y0 + 0.85 * t, 0, 1), color=c, lw=0.95)
    iax2.axhline(0.75, color=GRAY, ls="--", lw=0.5)
    iax2.set_xticks([]); iax2.set_yticks([])
    iax2.set_title(r"Constant $dV/dt$ across $V_{\mathrm{th}}$", fontsize=4.1, pad=1.5, color=GREEN)

    save_plate(fig, "fig_circuit_frac_dtc")


# ===========================================================================
# PLATE 5: fig_circuit_reset_cascaded (Fig. 7)
# ===========================================================================
def make_fig_circuit_reset_cascaded():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.90))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.18, 0.94], wspace=0.13)

    # (a) Injection-locked PLL / ILCM with real LC + cross-coupled NMOS + M_inj
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 5.2); ax.set_ylim(0, 3.6); ax.axis("off")
    ax.set_title("(a) ILPLL / ILCM w/ FTL Alignment", fontsize=6.8, pad=3)
    domain(ax, 0.08, 0.22, 5.04, 3.12, BG_RESET, BD_RESET, "Adler phase reset each T_REF; FTL tracks ω_free", lpos="bottom", fs=4.3)

    # Pulse generator
    ax.text(0.16, 2.28, r"$f_{\mathrm{REF}}$", fontsize=5.0, va="center")
    wire(ax, [(0.52, 2.28), (0.72, 2.28)], arrow=True)
    blk(ax, 0.72, 2.02, 0.84, 0.52, "PG", "narrow pulse", fs=5.2, sub_fs=3.9, ec=PURPLE)
    wire(ax, [(1.56, 2.28), (2.06, 2.28)], arrow=True, color=PURPLE)
    ax.text(1.81, 2.40, r"$V_{\mathrm{inj}}$", fontsize=4.3, color=PURPLE, ha="center")

    # LC Tank top
    vdd(ax, 3.22, 3.04, s=0.09, label=r"$V_{DD}$", fs=4.5)
    inductor(ax, 2.42, 2.74, 3.22, 2.74, n_turns=3, rad=0.065, side=1)
    inductor(ax, 3.22, 2.74, 4.02, 2.74, n_turns=3, rad=0.065, side=1)
    wire(ax, [(3.22, 3.04), (3.22, 2.74)], lw=0.75)
    dot(ax, 3.22, 2.74, r=0.036)
    wire(ax, [(2.42, 2.74), (2.42, 1.98)], lw=0.75)
    wire(ax, [(4.02, 2.74), (4.02, 1.98)], lw=0.75)
    capacitor(ax, 2.42, 2.42, 4.02, 2.42, plate=0.09, gap=0.05, varactor=True, label=r"$C_{\mathrm{bank}}$", lpos="bottom", fs=4.0)
    # Injection switch M_inj bridging differential tank nodes
    switch_h(ax, 2.42, 2.15, 4.02, label=r"$M_{\mathrm{inj}}$", fs=4.4)
    dot(ax, 2.42, 2.15, r=0.034, color=PURPLE)
    dot(ax, 4.02, 2.15, r=0.034, color=PURPLE)
    wire(ax, [(2.06, 2.28), (2.06, 2.28)], color=PURPLE)
    wire(ax, [(2.06, 2.28), (2.06, 2.50), (3.22, 2.50), (3.22, 2.28)], ls="--", color=PURPLE, lw=0.65)

    # Cross-coupled NMOS M1, M2
    m1 = nmos(ax, 2.66, 1.68, s=0.17, flip=False, label=r"$M_1$", lx=-0.34, ly=-0.10, fs=4.2)
    m2 = nmos(ax, 3.78, 1.68, s=0.17, flip=True, label=r"$M_2$", lx=0.22, ly=-0.10, fs=4.2)
    wire(ax, [m1["d"], (2.42, m1["d"][1]), (2.42, 2.15)], lw=0.75)
    wire(ax, [m2["d"], (4.02, m2["d"][1]), (4.02, 2.15)], lw=0.75)
    # Cross-couple gates
    wire(ax, [m1["g"], (2.88, 1.68), (3.56, 1.90), (4.02, 1.90)], lw=0.6, color=BLUE)
    wire(ax, [m2["g"], (3.56, 1.68), (2.88, 1.90), (2.42, 1.90)], lw=0.6, color=BLUE)
    # Tail current source
    wire(ax, [m1["s"], (3.22, m1["s"][1]), m2["s"]], lw=0.75)
    dot(ax, 3.22, m1["s"][1], r=0.032)
    current_src(ax, 3.22, 1.18, r=0.14, direction="down", label=r"$I_B$", lpos="right", fs=4.2)
    wire(ax, [(3.22, m1["s"][1]), (3.22, 1.32)], lw=0.75)
    gnd(ax, 3.22, 1.04, s=0.08)

    # Output & FTL
    wire(ax, [(4.02, 2.42), (4.98, 2.42)], arrow=True)
    ax.text(4.96, 2.52, r"$f_{\mathrm{OUT}}$", fontsize=4.9, ha="right")
    blk(ax, 1.12, 0.56, 2.86, 0.34, r"FTL / background PLL ($\div N$, PFD, LPF)", None, fs=4.2, fc=BG_CAL, ec=BD_CAL)
    wire(ax, [(4.56, 2.42), (4.56, 0.73), (3.98, 0.73)], arrow=True, color=ORANGE, lw=0.65)
    wire(ax, [(1.12, 0.73), (0.64, 0.73), (0.64, 1.72), (1.92, 1.72), (1.92, 2.42), (2.42, 2.42)], arrow=True, color=ORANGE, lw=0.65)
    ax.text(1.30, 1.60, r"$V_{\mathrm{tune}}$", fontsize=4.0, color=ORANGE, ha="center")

    # (b) MDLL with 2:1 MUX & sawtooth jitter envelope
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 5.4); ax2.set_ylim(0, 3.6); ax2.axis("off")
    ax2.set_title("(b) Multiplying DLL (MDLL) & Reset Envelope", fontsize=6.8, pad=3)
    domain(ax2, 0.08, 1.48, 5.24, 1.86, BG_RESET, BD_RESET, "MUX injects clean f_REF edge every N cycles", lpos="top", fs=4.3)

    ax2.text(0.18, 2.54, r"$f_{\mathrm{REF}}$", fontsize=5.0, color=BLUE, va="center")
    m = mux2(ax2, 0.90, 2.12, w=0.40, h=0.64)
    wire(ax2, [(0.56, 2.54), (0.72, 2.54), (0.72, m["in0"][1]), m["in0"]], arrow=True, color=BLUE, lw=0.8)
    # Inverter ring (VCDL)
    wire(ax2, [m["out"], (1.60, m["out"][1])], arrow=True)
    x_i = 1.60
    for j in range(3):
        pin_in, pin_out = inverter(ax2, x_i + 0.18, m["out"][1], w=0.26, h=0.26, bubble=True)
        wire(ax2, [(x_i, m["out"][1]), pin_in], lw=0.75)
        x_i = pin_out[0] + 0.18
    wire(ax2, [(x_i - 0.18, m["out"][1]), (4.98, m["out"][1])], arrow=True)
    ax2.text(4.96, m["out"][1] + 0.12, r"$f_{\mathrm{OUT}}$", fontsize=4.9, ha="right")
    ax2.text(2.45, 2.86, r"Current-starved VCDL ($T_d = T_{\mathrm{REF}}/N$)", fontsize=4.2, ha="center", color=GRAY)
    # Ring feedback to MUX in1
    dot(ax2, 4.46, m["out"][1], r=0.036)
    wire(ax2, [(4.46, m["out"][1]), (4.46, 1.82), (0.72, 1.82), (0.72, m["in1"][1]), m["in1"]], arrow=True, lw=0.75)
    # ÷N counter driving SEL
    blk(ax2, 2.65, 1.56, 0.88, 0.42, r"$\div N$", "SEL gen.", fs=4.7, sub_fs=3.7, ec=PURPLE)
    wire(ax2, [(2.65, 1.77), (1.10, 1.77), m["sel"]], arrow=True, color=PURPLE, lw=0.7)
    # Inset sawtooth variance reset curve
    iax = ax2.inset_axes([0.10, 0.08, 0.82, 0.30])
    t = np.linspace(0, 3.0, 300)
    iax.plot(t, 0.16 * t, color=RED, ls="--", lw=0.85, label=r"Free VCO ($\sigma^2\propto t$)")
    iax.plot(t, 0.16 * np.mod(t, 1.0), color=PURPLE, lw=1.05, label=r"MDLL (reset $/N$)")
    for k in [1, 2]:
        iax.axvline(k, color=GRAY, ls=":", lw=0.5)
    iax.set_xlim(0, 3); iax.set_ylim(0, 0.55)
    iax.set_xticks([0, 1, 2, 3]); iax.set_xticklabels(["0", r"$T_{\mathrm{REF}}$", r"$2T_{\mathrm{REF}}$", r"$3T_{\mathrm{REF}}$"], fontsize=4.2)
    iax.set_yticks([]); iax.set_ylabel(r"$\sigma_\phi^2$", fontsize=4.8, labelpad=2)
    iax.legend(loc="upper left", fontsize=4.0, frameon=True, facecolor="white", edgecolor="#CCCCCC", ncol=2)

    # (c) Cascaded dual-loop synthesizer
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_xlim(0, 4.4); ax3.set_ylim(0, 3.6); ax3.axis("off")
    ax3.set_title("(c) Cascaded Dual-Loop PLL", fontsize=6.8, pad=3)

    domain(ax3, 0.16, 1.98, 4.08, 1.24, BG_ANALOG, BD_ANALOG, "Stage 1: Clean-up multiplier (wide BW)", lpos="top", fs=4.2)
    ax3.text(0.24, 2.50, r"$f_{\mathrm{REF}}$", fontsize=4.8, va="center")
    wire(ax3, [(0.66, 2.50), (0.94, 2.50)], arrow=True)
    blk(ax3, 0.94, 2.22, 1.38, 0.56, r"$\mathrm{PLL}_1$ (Int-$N$)", r"$\times M$, SS/IL", fs=4.9, sub_fs=3.9)
    wire(ax3, [(2.32, 2.50), (3.40, 2.50)], arrow=True)
    ax3.text(3.38, 2.66, r"$f_{\mathrm{int}}=M f_{\mathrm{REF}}$", fontsize=4.3, ha="right", color=BLUE)
    # Inter-stage feedforward / shield
    wire(ax3, [(3.56, 2.50), (3.56, 1.15), (3.30, 1.15)], arrow=True, color=BLUE)

    domain(ax3, 0.16, 0.34, 4.08, 1.30, BG_DIG, BD_DIG, "Stage 2: Frac-N / mmWave synthesis", lpos="bottom", fs=4.2)
    blk(ax3, 1.56, 0.87, 1.74, 0.56, r"$\mathrm{PLL}_2$ (SS/BB-DPLL)", r"$\div(N+\alpha)$, DTC", fs=4.7, sub_fs=3.9)
    wire(ax3, [(1.56, 1.15), (0.52, 1.15)], arrow=True)
    ax3.text(0.50, 1.28, r"$f_{\mathrm{OUT}}$", fontsize=4.9, ha="left")
    # Optional QNC cancel arrow between stages
    wire(ax3, [(2.43, 1.43), (2.43, 2.22)], arrow=True, ls="--", color=ORANGE, lw=0.7)
    ax3.text(2.50, 1.82, "QNC / spur\ncancel", fontsize=4.0, color=ORANGE, va="center")

    save_plate(fig, "fig_circuit_reset_cascaded")


# ===========================================================================
# PLATE 6: fig_circuit_vco_blocks (Fig. 10)
# ===========================================================================
def make_fig_circuit_vco_blocks():
    setup_rc()
    fig = plt.figure(figsize=(7.16, 2.75))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.30, 0.94, 0.96], wspace=0.14)

    # (a) Class-F2/3 harmonic-shaped transformer LC VCO
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 5.4); ax.set_ylim(0, 3.5); ax.axis("off")
    ax.set_title(r"(a) Class-F$_{2/3}$ Transformer LC VCO", fontsize=6.8, pad=3)
    domain(ax, 0.08, 0.22, 5.24, 3.04, BG_ANALOG, BD_ANALOG, r"Resonances at $f_0$ & $3f_0$ + $2f_0$ tail filter", lpos="bottom", fs=4.2)

    # Primary/secondary coupled inductors (transformer)
    vdd(ax, 1.98, 2.98, s=0.09, label=r"$V_{DD}$", fs=4.4)
    inductor(ax, 1.12, 2.66, 1.98, 2.66, n_turns=3, rad=0.068, side=1)
    inductor(ax, 1.98, 2.66, 2.84, 2.66, n_turns=3, rad=0.068, side=1)
    wire(ax, [(1.98, 2.98), (1.98, 2.66)], lw=0.75)
    # Coupling lines + k label
    ax.plot([1.22, 2.74], [2.52, 2.52], color=GRAY, lw=0.55)
    ax.plot([1.22, 2.74], [2.46, 2.46], color=GRAY, lw=0.55)
    ax.text(1.98, 2.39, r"$k$ ($f_0,3f_0$)", fontsize=3.9, ha="center", va="top", color=BLUE,
            bbox=dict(boxstyle="round,pad=0.06", fc=BG_ANALOG, ec="none", alpha=0.85))
    # Secondary winding
    inductor(ax, 1.12, 2.22, 2.84, 2.22, n_turns=4, rad=0.060, side=-1)
    capacitor(ax, 1.12, 1.94, 2.84, 1.94, plate=0.08, gap=0.05, varactor=True, label=r"$C_s$", lpos="bottom", fs=3.9)
    wire(ax, [(1.12, 2.66), (1.12, 1.66)], lw=0.75)
    wire(ax, [(2.84, 2.66), (2.84, 1.66)], lw=0.75)

    # Cross-coupled NMOS M1, M2
    m1 = nmos(ax, 1.40, 1.40, s=0.17, flip=False, label=r"$M_1$", lx=-0.34, ly=-0.10, fs=4.2)
    m2 = nmos(ax, 2.56, 1.40, s=0.17, flip=True, label=r"$M_2$", lx=0.22, ly=-0.10, fs=4.2)
    wire(ax, [m1["d"], (1.12, m1["d"][1]), (1.12, 1.66)], lw=0.75)
    wire(ax, [m2["d"], (2.84, m2["d"][1]), (2.84, 1.66)], lw=0.75)
    wire(ax, [m1["g"], (1.62, 1.40), (2.34, 1.60), (2.84, 1.60)], lw=0.6, color=BLUE)
    wire(ax, [m2["g"], (2.34, 1.40), (1.62, 1.60), (1.12, 1.60)], lw=0.6, color=BLUE)
    # 2f0 tail LC filter
    wire(ax, [m1["s"], (1.98, m1["s"][1]), m2["s"]], lw=0.75)
    dot(ax, 1.98, m1["s"][1], r=0.032)
    wire(ax, [(1.98, m1["s"][1]), (1.98, 1.00)], lw=0.7)
    inductor(ax, 1.72, 0.96, 1.72, 0.56, n_turns=3, rad=0.055, label=r"$L_{2f}$", lpos="left", fs=3.9)
    capacitor(ax, 2.24, 0.96, 2.24, 0.56, plate=0.08, gap=0.04, label=r"$C_{2f}$", lpos="right", fs=3.9)
    wire(ax, [(1.72, 0.96), (2.24, 0.96)], lw=0.65)
    wire(ax, [(1.72, 0.56), (2.24, 0.56)], lw=0.65)
    gnd(ax, 1.98, 0.56, s=0.07)

    # Inset waveform: pseudo-square Class-F + flattened ISF
    iax = ax.inset_axes([0.60, 0.28, 0.36, 0.52])
    th = np.linspace(0, 2 * np.pi, 200)
    iax.plot(th, np.sin(th) + 0.26 * np.sin(3 * th), color=BLUE, lw=1.0, label=r"$V_D$ (pseudo-sq.)")
    iax.plot(th, 0.45 * np.cos(th) ** 3, color=RED, ls="--", lw=0.85, label=r"ISF $\Gamma(\theta)$")
    iax.axhline(0, color=GRAY, lw=0.4, ls=":")
    iax.set_xlim(0, 2 * np.pi); iax.set_ylim(-1.3, 1.35)
    iax.set_xticks([]); iax.set_yticks([])
    iax.legend(loc="lower left", fontsize=3.7, frameon=True, facecolor="white", edgecolor="#CCCCCC")
    iax.set_title("1/f upconv. supp.", fontsize=4.0, pad=1.5)

    # (b) M-Core Coupled LC VCO Network
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 4.2); ax2.set_ylim(0, 3.5); ax2.axis("off")
    ax2.set_title(r"(b) 4-Core Coupled LC Network", fontsize=6.8, pad=3)
    domain(ax2, 0.08, 0.22, 4.04, 3.04, BG_DIG, BD_DIG, r"$-10\log_{10}M = -6\,$dB PN @ $4\times P$", lpos="bottom", fs=4.2)

    centers = [(1.22, 2.38, "Core 1"), (2.98, 2.38, "Core 2"), (2.98, 1.24, "Core 3"), (1.22, 1.24, "Core 4")]
    for cx, cy, lbl in centers:
        blk(ax2, cx - 0.56, cy - 0.34, 1.12, 0.68, lbl, r"$L, C, -g_m$", fs=5.0, sub_fs=3.9, fc="white", ec=GREEN)
    # Coupling links (magnetic/cap coupling)
    for (x1, y1, _), (x2, y2, _) in [(centers[0], centers[1]), (centers[1], centers[2]),
                                     (centers[2], centers[3]), (centers[3], centers[0])]:
        if y1 == y2:
            lo, hi = min(x1, x2) + 0.56, max(x1, x2) - 0.56
            resistor(ax2, lo, y1, hi, y1, n_peaks=3, amp=0.05, lw=0.75, color=BLUE)
        else:
            lo, hi = min(y1, y2) + 0.34, max(y1, y2) - 0.34
            resistor(ax2, x1, lo, x1, hi, n_peaks=3, amp=0.05, lw=0.75, color=BLUE)
    ax2.text(2.10, 1.81, "In-phase\ncoupling\n(R/C/k)", ha="center", va="center", fontsize=4.4, color=BLUE)

    # (c) PLL-XO Co-Designed Reference Interface
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_xlim(0, 4.4); ax3.set_ylim(0, 3.5); ax3.axis("off")
    ax3.set_title("(c) PLL–XO Co-Design Boundary", fontsize=6.8, pad=3)
    domain(ax3, 0.08, 0.22, 4.24, 3.04, BG_CAL, BD_CAL, r"FoM$_{\mathrm{JP}}$ includes XO + slicer power", lpos="bottom", fs=4.1)

    # Crystal motional RLC || C0
    ax3.text(1.42, 2.86, "Quartz Crystal (XTAL)", fontsize=4.5, ha="center", color=ORANGE, style="italic")
    wire(ax3, [(0.44, 2.02), (0.68, 2.02)], lw=0.8)
    wire(ax3, [(0.68, 2.02), (0.68, 2.52), (0.86, 2.52)], lw=0.75)
    inductor(ax3, 0.86, 2.52, 1.42, 2.52, n_turns=3, rad=0.05, label=r"$L_m$", lpos="top", fs=3.8)
    capacitor(ax3, 1.42, 2.52, 1.72, 2.52, plate=0.07, gap=0.04, label=r"$C_m$", lpos="top", fs=3.8)
    resistor(ax3, 1.72, 2.52, 2.16, 2.52, n_peaks=4, amp=0.04, label=r"$R_m$", lpos="top", fs=3.8)
    wire(ax3, [(2.16, 2.52), (2.28, 2.52), (2.28, 2.02)], lw=0.75)
    # Parallel C0
    wire(ax3, [(0.68, 2.02), (0.68, 1.70), (1.36, 1.70)], lw=0.75)
    capacitor(ax3, 1.36, 1.70, 1.62, 1.70, plate=0.08, gap=0.04, label=r"$C_0$", lpos="bottom", fs=3.8)
    wire(ax3, [(1.62, 1.70), (2.28, 1.70), (2.28, 2.02)], lw=0.75)
    dot(ax3, 0.68, 2.02, r=0.032); dot(ax3, 2.28, 2.02, r=0.032)

    # Pulse-injection driver + PLL core
    blk(ax3, 2.58, 1.74, 0.90, 0.56, "Pulse-Inj.\nSlicer", "low jitter", fs=4.4, sub_fs=3.7, ec=ORANGE)
    wire(ax3, [(2.28, 2.02), (2.58, 2.02)], arrow=True)
    wire(ax3, [(3.48, 2.02), (4.16, 2.02)], arrow=True)
    ax3.text(4.12, 2.14, r"$f_{\mathrm{REF}}$", fontsize=4.6, ha="right")
    blk(ax3, 1.28, 0.72, 2.20, 0.56, "Low-Jitter PLL Core", "54.5–63.3 fs incl. XO", fs=4.7, sub_fs=3.9, fc="white", ec=INK)
    wire(ax3, [(3.82, 2.02), (3.82, 1.00), (3.48, 1.00)], arrow=True)
    wire(ax3, [(1.28, 1.00), (0.44, 1.00), (0.44, 2.02)], arrow=True, ls="--", color=ORANGE, lw=0.7)
    ax3.text(0.84, 1.12, "self-align\nfeedback", fontsize=3.7, color=ORANGE, ha="center")

    save_plate(fig, "fig_circuit_vco_blocks")


def cleanup_legacy_diagrams():
    legacy = [
        "diag_cppll", "diag_frac", "diag_adpll", "diag_sspll",
        "diag_ilpll", "diag_mdll", "diag_bbpll", "diag_cascaded", "diag_ros",
    ]
    removed = 0
    for d in (PAPER_DIR, FIG_DIR):
        for stem in legacy:
            for ext in (".png", ".pdf", ".svg"):
                p = d / f"{stem}{ext}"
                if p.exists():
                    p.unlink()
                    removed += 1
    print(f"removed {removed} legacy cartoon diagram files")


def main():
    make_fig_taxonomy_noise()
    make_fig_circuit_cp_sspll()
    make_fig_circuit_adpll_bbpll()
    make_fig_circuit_frac_dtc()
    make_fig_circuit_reset_cascaded()
    make_fig_circuit_vco_blocks()
    cleanup_legacy_diagrams()


if __name__ == "__main__":
    main()
