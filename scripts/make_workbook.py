#!/usr/bin/env python3
"""Build a WICS-style workbook for the PLL survey.
Layout follows the Michigan WICS Ultra-Low Power Radio Survey sheet:
Readme with citation, one master tab (units in headers, freeze + filter,
live-formula derived columns, per-family helper columns for chart series),
separate VCO tab, chart tab named by question."""
import csv, re
from pathlib import Path
import openpyxl
from openpyxl.styles import Font
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.chart.axis import ChartLines

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT/"data/processed/pll_vco_unified.csv", encoding="utf-8")))
pll = [r for r in rows if r["topic"] == "PLL"]
vco = [r for r in rows if r["topic"] == "VCO"]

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
FAMILIES = [c for c, _ in CATS] + ["Other/int-N"]

wb = openpyxl.Workbook()
ws = wb.active; ws.title = "Readme"
readme = [
    "Silicon Phase-Locked Loop Survey",
    "ai4icer — github.com/ai4icer/phase-locked-loop-survey",
    "",
    "This information may be reproduced in publications, however please use the following reference:",
    'ai4icer, "Silicon Phase-Locked Loop Survey," [online]. github.com/ai4icer/phase-locked-loop-survey',
    "",
    "To filter the data being plotted, select the PLL Publications tab, then Data > Filter views > Create new temporary filter view.",
    "FoM_JP is a live formula: 10*LOG10(Power[mW] * (Jitter[fs]*1e-15)^2). Jitter integration bands are stated for only ~5% of entries; treat FoM as a diffusion metric, not a strict ranking.",
    "Missing values are blank (NR), never imputed. Quality flags mark simulated, DLL, unit-corrected and suspect entries.",
    "",
    "Acknowledgements",
    "Dataset includes the ETH-EECIS PLL Survey by Parham Davami and Taekwang Jang (MIT License), with attribution.",
    "Layout follows the Michigan WICS Ultra-Low Power Radio Survey (David D. Wentzloff).",
    "Code MIT; data CC-BY 4.0 (ETH-EECIS subset MIT).",
    f"Rows: {len(pll)} PLL designs (2003-2026, 13 venues) + {len(vco)} VCO entries.",
]
for i, line in enumerate(readme, 1):
    ws.cell(row=i, column=1, value=line)
ws["A1"].font = Font(bold=True, size=14)
ws.column_dimensions["A"].width = 110

HEADERS = ["ID", "YEAR", "VENUE", "TITLE", "AUTHORS", "INSTITUTION", "SOURCE",
           "FAMILY", "OSCILLATOR", "INT/FRAC", "F_OUT [GHz]", "F_REF [MHz]",
           "TUNING RANGE [%]", "POWER [mW]", "JITTER [fs]", "JITTER BAND",
           "REF SPUR [dBc]", "FRAC SPUR [dBc]", "PN@1MHz [dBc/Hz]",
           "PROCESS [nm]", "VDD [V]", "AREA [mm2]", "FoM_JP [dB]",
           "SIMULATED", "QUALITY FLAGS", "VENUES (ALL)"]
HELPER_START = len(HEADERS) + 2  # one blank separator column

def num(v):
    try: return float(v) if v not in ("", None) else None
    except ValueError: return None

def build_sheet(title, data):
    ws = wb.create_sheet(title)
    headers = HEADERS + [""] + FAMILIES
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=j, value=h)
        c.font = Font(bold=True, size=10)
    for i, r in enumerate(data, 2):
        vals = [i-1, int(r["year"]), r["venue"], r["title"], r["authors"],
                r["institution"], r["sources"], classify(r), r["oscillator"],
                r["int_frac"], num(r["f_center_ghz"]), num(r["f_ref_mhz"]),
                num(r["tuning_range_pct"]), num(r["power_mw"]),
                num(r["jitter_fs"]), r["jitter_integration"],
                num(r["ref_spur_dbc"]), num(r["frac_spur_dbc"]),
                num(r["pn_1mhz_dbc_hz"]), num(r["process_nm"]),
                num(r["vdd_v"]), num(r["area_mm2"]), None,
                r["simulated"], r["quality_flag"], r["venues_all"]]
        for j, v in enumerate(vals, 1):
            if v not in (None, ""): ws.cell(row=i, column=j, value=v)
        # FoM live formula (col W=23): power N=14, jitter O=15
        ws.cell(row=i, column=23,
                value=f'=IF(AND(ISNUMBER(N{i}),ISNUMBER(O{i})),10*LOG10(N{i}*(O{i}*1E-15)^2),"")')
        # helper columns: jitter if family matches (for chart series)
        for k, fam in enumerate(FAMILIES):
            col = HELPER_START + k
            letter = openpyxl.utils.get_column_letter(col)
            ws.cell(row=i, column=col,
                    value=f'=IF(AND($H{i}="{fam}",ISNUMBER($O{i})),$O{i},"")')
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{openpyxl.utils.get_column_letter(len(headers))}{len(data)+1}"
    widths = {"A": 6, "B": 7, "C": 10, "D": 80, "E": 24, "F": 20, "G": 30,
              "H": 16, "I": 12, "J": 10, "K": 12, "L": 12, "M": 14, "N": 12,
              "O": 12, "P": 16, "Q": 13, "R": 13, "S": 15, "T": 12, "U": 9,
              "V": 11, "W": 12, "X": 11, "Y": 26, "Z": 20}
    for col, w in widths.items(): ws.column_dimensions[col].width = w
    return ws

ws_pll = build_sheet("PLL Publications", pll)
build_sheet("VCO Publications", vco)

# Chart tab: power vs jitter, one series per family (helper columns)
ws_ch = wb.create_sheet("P vs Jitter - Family")
chart = ScatterChart()
chart.title = "Power vs. RMS jitter by family"
chart.x_axis.title = "Power [mW]"; chart.y_axis.title = "RMS jitter [fs]"
chart.x_axis.scaling.logBase = 10; chart.y_axis.scaling.logBase = 10
chart.height, chart.width = 11, 19
n = len(pll) + 1
xvals = Reference(ws_pll, min_col=14, min_row=2, max_row=n)
for k, fam in enumerate(FAMILIES):
    yvals = Reference(ws_pll, min_col=HELPER_START+k, min_row=1, max_row=n)
    s = Series(yvals, xvals, title=fam)
    s.marker.symbol = "circle"; s.marker.size = 4
    s.graphicalProperties.line.noFill = True
    chart.series.append(s)
ws_ch.add_chart(chart, "A1")
ws_ch["A24"] = "Filter the PLL Publications tab to re-plot subsets. FoM diagonals: see paper Fig. 1."

out = ROOT/"data/processed/pll_survey_workbook.xlsx"
wb.save(out)
print("saved", out, "PLL", len(pll), "VCO", len(vco))
