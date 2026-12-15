#!/usr/bin/env python3
"""JSSC-style architecture diagrams: black line art, circuit blocks,
rectangular feedback paths. Replaces make_diagrams.py output."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Polygon
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
plt.rcParams.update({"font.family": "serif", "font.size": 7,
                     "mathtext.fontset": "stix"})

def box(ax, x, y, w, h, label, sub=None, fs=7):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="white", ec="black", lw=0.9))
    ax.text(x + w/2, y + h/2 + (0.09 if sub else 0), label, ha="center", va="center", fontsize=fs)
    if sub:
        ax.text(x + w/2, y + h/2 - 0.16, sub, ha="center", va="center", fontsize=5.5, style="italic")
    return (x, x + w, y + h/2)

def arrow(ax, x1, y1, x2, y2, label=None, ly=0.14, fs=6):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color="black",
                                shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2)/2, y1 + ly, label, ha="center", va="bottom", fontsize=fs)

def path(ax, pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs[:-1], ys[:-1], color="black", lw=0.9)
    ax.annotate("", xy=pts[-1], xytext=pts[-2],
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color="black",
                                shrinkA=0, shrinkB=0))

def dot(ax, x, y):
    ax.plot([x], [y], "ko", ms=3)

def newfig(title):
    fig, ax = plt.subplots(figsize=(3.4, 1.55))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.4); ax.axis("off")
    ax.set_title(title, fontsize=8, pad=2)
    return fig, ax

def save(fig, name):
    for d in (ROOT/"figures", ROOT/"paper"):
        fig.savefig(d/f"{name}.png", dpi=300, bbox_inches="tight")
        fig.savefig(d/f"{name}.pdf", bbox_inches="tight")
    plt.close(fig); print(name)

Y, H = 2.2, 0.95   # main chain baseline / height
CY = Y + H/2

def chain(ax, blocks, ref="$f_{REF}$", out="$f_{OUT}$"):
    """blocks: list of (label, sub). Returns list of (x0,x1,cy)."""
    n = len(blocks); gap = 0.55
    w = (10 - 1.7 - gap*(n-1)) / n
    pos = []; x = 0.95
    ax.text(0.1, CY, ref, va="center", fontsize=7)
    arrow(ax, 0.75, CY, 0.95, CY)
    for label, sub in blocks:
        pos.append(box(ax, x, Y, w, H, label, sub))
        x += w
        if label != blocks[-1][0] or len(pos) < n:
            if len(pos) < n:
                arrow(ax, x, CY, x + gap, CY)
                x += gap
    arrow(ax, pos[-1][1], CY, pos[-1][1] + 0.55, CY)
    ax.text(pos[-1][1] + 0.6, CY, out, va="center", fontsize=7)
    return pos

def feedback(ax, pos, fb_label, fb_sub=None, from_idx=-1, to_idx=0, yfb=0.85):
    x_out = pos[from_idx][1] + 0.28
    x_in = (pos[to_idx][0] + pos[to_idx][1]) / 2
    dot(ax, x_out, CY)
    path(ax, [(x_out, CY), (x_out, yfb), (x_in, yfb), (x_in, Y - 0.02)])
    ax.text((x_out + x_in)/2, yfb - 0.34, fb_label, ha="center", fontsize=6.5)
    if fb_sub:
        ax.text((x_out + x_in)/2, yfb - 0.68, fb_sub, ha="center", fontsize=5.5, style="italic")

# 1 CPPLL
fig, ax = newfig("Charge-pump PLL")
pos = chain(ax, [("PFD", None), ("CP", "$I_{CP}$"), ("LPF", "$R_1C_1C_2$"), ("VCO", "LC / ring")])
ax.text((pos[2][1]+pos[3][0])/2, CY+0.32, "$V_{CTRL}$", ha="center", fontsize=6)
feedback(ax, pos, "÷N  divider", "feedback phase = $f_{OUT}/N$")
save(fig, "diag_cppll")

# 2 Fractional-N with DSM + DTC
fig, ax = newfig("Fractional-N PLL with DTC cancellation")
pos = chain(ax, [("PFD", None), ("CP", None), ("LPF", None), ("VCO", None)])
feedback(ax, pos, "÷(N+α)  MMD + ΣΔ modulator", "quantization error → DTC cancels at PFD input")
# DTC on ref path
box(ax, 0.95, 3.55, 1.5, 0.62, "DTC", None, fs=6.5)
path(ax, [(1.7, 3.55), (1.7, Y+H+0.02)])
ax.text(2.6, 3.86, "ΣΔ error word", fontsize=5.5, style="italic", va="center")
save(fig, "diag_frac")

# 3 ADPLL
fig, ax = newfig("All-digital PLL")
pos = chain(ax, [("TDC", "phase error"), ("DLF", "$K_P$ + $K_I/z$"), ("DCO", "OTW")])
feedback(ax, pos, "÷N  divider (or phase accumulator)", "reference retiming at $f_{REF}$")
save(fig, "diag_adpll")

# 4 Sub-sampling
fig, ax = newfig("Sub-sampling PLL")
pos = chain(ax, [("SSP", "sampler"), ("$g_m$ + CP", None), ("LPF", None), ("VCO", None)])
feedback(ax, pos, "frequency-locked loop (÷N + PFD)", "coarse lock; SSP sets phase noise", yfb=0.85)
ax.text(5, 3.95, "no divider in phase path: PD/CP noise not multiplied by $N^2$",
        ha="center", fontsize=5.5, style="italic")
save(fig, "diag_sspll")

# 5 Injection-locked
fig, ax = newfig("Injection-locked PLL / clock multiplier")
pos = chain(ax, [("Pulse\ngenerator", None), ("Injection\ndevice", None), ("Oscillator", "free-running")])
feedback(ax, pos, "background PLL (÷N + PFD + CP + LPF)", "centers free-running frequency", yfb=0.85)
save(fig, "diag_ilpll")

# 6 MDLL
fig, ax = newfig("Multiplying DLL")
pos = chain(ax, [("Edge\ncombiner", None), ("Delay line", "VCDL")])
# feedback from delay line output to combiner
x_out = pos[1][1] + 0.28; x_in = (pos[0][0]+pos[0][1])/2
dot(ax, x_out, CY)
path(ax, [(x_out, CY), (x_out, 0.85), (x_in, 0.85), (x_in, Y-0.02)])
ax.text(5, 0.50, "÷N in feedback; reference edge replaces every N-th edge: jitter does not accumulate",
        ha="center", fontsize=5.5, style="italic")
ax.text(5, 3.95, "DLL loop sets total delay = $T_{REF}$", ha="center", fontsize=5.5, style="italic")
save(fig, "diag_mdll")

# 7 Bang-bang
fig, ax = newfig("Bang-bang PLL")
pos = chain(ax, [("BBPD", "1-bit"), ("DLF", "prop. + int."), ("DCO", None)])
feedback(ax, pos, "÷N  divider", "limit cycle sets jitter floor")
save(fig, "diag_bbpll")

# 8 Cascaded
fig, ax = newfig("Cascaded PLL")
pos = chain(ax, [("PLL1", "clean-up"), ("PLL2", "fractional-N")])
ax.text((pos[0][1]+pos[1][0])/2, CY+0.32, "$f_{REF2}$", ha="center", fontsize=6)
ax.text(5, 0.9, "stage 1 filters reference noise; stage 2 sets output frequency",
        ha="center", fontsize=5.5, style="italic")
ax.text(5, 0.55, "quantization-noise cancellation between stages in recent designs",
        ha="center", fontsize=5.5, style="italic")
save(fig, "diag_cascaded")

# 9 Reference oversampling
fig, ax = newfig("Reference-oversampling PLL")
pos = chain(ax, [("OS-PD", "oversampling"), ("CP / DLF", None), ("VCO / DCO", None)])
feedback(ax, pos, "multi-phase divider taps", "PD samples $M$ phases per reference period")
save(fig, "diag_ros")
