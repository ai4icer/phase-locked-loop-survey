#!/usr/bin/env python3
"""Plot your own PLL design against the survey database in ETH-EECIS style.

Usage:
  python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72 --name "My PLL"
  python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72 --since 2020

Writes compare_power_jitter.svg/.png, compare_spur_fom.svg/.png, and
compare_jitter_spur.svg/.png in --outdir (default: current directory).
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_eth_plots as eth


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--power", type=float, required=True, help="Power [mW]")
    ap.add_argument("--jitter", type=float, required=True, help="RMS integrated jitter [fs]")
    ap.add_argument("--spur", type=float, default=None, help="Fractional spur [dBc]")
    ap.add_argument("--area", type=float, default=None, help="Active area [mm^2]")
    ap.add_argument("--osc", choices=["LC", "Ring"], default=None, help="Oscillator type")
    ap.add_argument("--name", default="Your design", help="Label for highlighted red star")
    ap.add_argument("--since", type=int, default=None, help="Only compare against papers >= YEAR")
    ap.add_argument("--outdir", default=".", help="Output directory")
    args = ap.parse_args()

    fom = 10.0 * math.log10(args.power * (args.jitter * 1e-15) ** 2)
    print(f"{args.name}: Power={args.power} mW, Jitter={args.jitter} fs, FoM_JP={fom:.1f} dB")

    rows = eth.load_clean_plls(since=args.since)
    outdir = Path(args.outdir)
    hl = {
        "power": args.power,
        "jitter": args.jitter,
        "spur": args.spur,
        "fom": fom,
        "area": args.area,
        "osc": args.osc,
        "name": args.name,
    }
    eth.plot_power_jitter(rows, outdir / "compare_power_jitter", highlight=hl, since=args.since)
    if args.spur is not None:
        eth.plot_spur_fom(rows, outdir / "compare_spur_fom", highlight=hl)
        eth.plot_jitter_spur(rows, outdir / "compare_jitter_spur", highlight=hl)


if __name__ == "__main__":
    main()
