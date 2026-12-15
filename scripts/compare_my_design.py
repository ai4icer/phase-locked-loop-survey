#!/usr/bin/env python3
"""Plot your own PLL design against the survey database.

Usage:
  python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72
  python3 scripts/compare_my_design.py --power 5 --jitter 80 --name "My PLL"

Writes compare_power_jitter.png, compare_jitter_spur.png and
compare_spur_fom.png in the current directory, with your design
highlighted as a red star. Inspired by the ETH-EECIS PLL Survey's
compare-your-design workflow."""
import argparse, csv, math, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--power", type=float, required=True, help="power [mW]")
ap.add_argument("--jitter", type=float, required=True, help="rms jitter [fs]")
ap.add_argument("--spur", type=float, default=None, help="fractional spur [dBc]")
ap.add_argument("--name", default="Your design")
args = ap.parse_args()

rows = [r for r in csv.DictReader(open(ROOT/"data/processed/pll_vco_unified.csv", encoding="utf-8"))
        if r["topic"] == "PLL" and r["simulated"] != "Y"
        and "dll_not_pll" not in r["quality_flag"]]
def num(r, k):
    try: return float(r[k]) if r[k] else None
    except ValueError: return None
CATS = [("Cascaded", r"cascaded|dual-loop"), ("Sub-sampling", r"sub-?sampling|sspll"),
        ("Injection-locked", r"injection[- ]lock"), ("MDLL", r"\bmdll\b"),
        ("Bang-bang", r"bang[- ]bang"), ("ADPLL/DPLL", r"adpll|all-digital|dpll"),
        ("CPPLL/analog", r"charge[- ]pump|cppll"), ("Fractional-N", r"fractional")]
def classify(r):
    t = (r["title"] + " " + r["arch_technique"]).lower()
    for n, p in CATS:
        if re.search(p, t): return n
    return "Other/int-N"
COLORS = {"Cascaded": "#0072B2", "Sub-sampling": "#D55E00",
          "Injection-locked": "#009E73", "MDLL": "#CC79A7",
          "Bang-bang": "#E69F00", "ADPLL/DPLL": "#56B4E9",
          "CPPLL/analog": "#332288", "Fractional-N": "#DDCC77",
          "Other/int-N": "#999999"}
plt.rcParams.update({"font.family": "serif", "font.size": 10,
                     "axes.grid": True, "grid.alpha": 0.3})
fom = 10*math.log10(args.power*(args.jitter*1e-15)**2)
print(f"{args.name}: FoM_JP = {fom:.1f} dB")

def scatter(fname, xk, yk, xl, yl, title, mx, my, logx=False, logy=False):
    fig, ax = plt.subplots(figsize=(8, 6))
    for fam, col in COLORS.items():
        pts = [(num(r, xk), num(r, yk)) for r in rows
               if classify(r) == fam and num(r, xk) and num(r, yk)]
        if pts:
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=22,
                       alpha=0.65, color=col, label=fam, edgecolors="none")
    ax.scatter([mx], [my], s=420, marker="*", color="red",
               edgecolors="darkred", zorder=5, label=args.name)
    if logx: ax.set_xscale("log")
    if logy: ax.set_yscale("log")
    ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title)
    ax.legend(fontsize=8, ncol=2)
    fig.savefig(fname, dpi=200, bbox_inches="tight"); plt.close(fig)
    print("wrote", fname)

scatter("compare_power_jitter.png", "power_mw", "jitter_fs",
        "Power [mW]", "RMS jitter [fs]", "Power vs. jitter",
        args.power, args.jitter, logx=True, logy=True)
if args.spur is not None:
    scatter("compare_jitter_spur.png", "frac_spur_dbc", "jitter_fs",
            "Fractional spur [dBc]", "RMS jitter [fs]",
            "Jitter vs. fractional spur", args.spur, args.jitter, logy=True)
    scatter("compare_spur_fom.png", "frac_spur_dbc", "fom_jp_db",
            "Fractional spur [dBc]", "FoM_JP [dB]",
            "Fractional spur vs. FoM", args.spur, fom)
