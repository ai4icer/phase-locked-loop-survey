#!/usr/bin/env python3
"""Repair structurally shifted CSV rows, clean LaTeX/IEEE title markup,
and flag pure non-PLL entries (ADCs, sensor readouts, CDRs) in topic=='PLL'.
Idempotent."""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data/pll_vco_unified.csv"
DB = ROOT / "data/pll_survey_unified.sqlite"

FIELDS = [
    "topic", "venue", "year", "authors", "institution", "title",
    "arch_class", "arch_type", "arch_technique", "oscillator", "int_frac",
    "f_ref_mhz", "f_test_ghz", "f_center_ghz", "f_min_ghz", "f_max_ghz",
    "tuning_range_pct", "power_mw", "vdd_v", "jitter_fs", "jitter_integration",
    "fom_jp_db", "pn_raw", "pn_1mhz_dbc_hz", "frac_spur_dbc", "ref_spur_dbc",
    "process_nm", "area_mm2", "fom_reported_db", "simulated", "notes",
    "quality_flag", "venues_all", "n_sources",
]

NON_PLL_PATTERNS = [
    r"vco-based sensor readout",
    r"purely vco-based ct\s+adc",
    r"pam4 cdr",
    r"adaptive digital cdr circuit",
    r"qpll-timed direct-rf-sampling bandpass adc",
]

def add_flag(r: dict, flag: str) -> None:
    cur = [x for x in (r.get("quality_flag") or "").split(";") if x]
    if flag not in cur:
        cur.append(flag)
    r["quality_flag"] = ";".join(cur)

def clean_title(t: str) -> str:
    if not t:
        return t
    replacements = [
        ("/spl mu/", "μ"),
        ("/spl Delta/", "Δ"),
        ("/spl Sigma/", "Σ"),
        ("/sup th/", "th"),
        ("\\textfs_\\textrms", "fsrms"),
        ("\\mathbffs_\\textrms", "fsrms"),
        ("\\textkHz_\\textrms", "kHzrms"),
        ("\\textmV_\\textpp", "mVpp"),
        ("\\textdB", "dB"),
        ("\\textFoM_\\textT", "FoMT"),
        ("FoM_\\J", "FoMJ"),
        ("\\textGHz", "GHz"),
        ("\\textNoise", "Noise"),
        ("\\textlogN_\\mathrmd\\mathrmi\\mathrmv", "logN_div"),
        ("\\text th", "th"),
        ("8^\\text th", "8th"),
        ("\\textrms$", "rms"),
        ("\\textrms", "rms"),
        ("\\mathbf1.98\\mu \\mathbfS", "1.98μS"),
        ("\\mu \\s", "μs"),
        ("$\\mu\\hboxm$", "μm"),
        ("$\\mu$m", "μm"),
        ("$\\Delta\\Sigma$", "ΔΣ"),
        ("$\\Delta \\Sigma $", "ΔΣ"),
        ("$\\Delta \\Sigma$", "ΔΣ"),
        ("\\Delta \\Sigma", "ΔΣ"),
        ("$\\Delta-\\Sigma$", "Δ-Σ"),
        ("Fractional- $N$", "Fractional-N"),
        ("Fractional-$N$", "Fractional-N"),
        ("Integer- $N$", "Integer-N"),
        ("Integer-$N$", "Integer-N"),
        (" $V$ -Band", " V-Band"),
        ("<sub>\\rm VCO</sub>", "_VCO"),
        ("_x0002_", "-"),
        ("\\u00a0", " "),
        ("\u00a0", " "),
    ]
    for old, new in replacements:
        t = t.replace(old, new)
    # Remove any leftover stray \text or \mathrm commands cleanly
    t = re.sub(r"\\text\s*", "", t)
    t = re.sub(r"\s{2,}", " ", t).strip()
    return t

def repair():
    repaired = []
    titles_cleaned = 0
    non_pll_flagged = 0

    raw_rows = []
    with open(CSV, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == FIELDS, f"Unexpected header: {header}"
        for idx, rec in enumerate(reader):
            if len(rec) == 35:
                # Shifted Row A: TMTT 2019 NTU Cascaded PLL (unquoted comma in pn_raw)
                if "93.4" in rec[5] and "104.8-GHz" in rec[5] and rec[1] == "TMTT":
                    d = {k: "" for k in FIELDS}
                    d.update(
                        topic="PLL",
                        venue="TMTT",
                        year="2019",
                        authors="Yi Xiang, Zhipeng Liang, Guangyin Feng, Fanyi Meng, Cheng Wang, Chenyang Li, Kaituo Yang, Bei Liu, Chirn Chye Boon",
                        institution="Nanyang Technological University (NTU)",
                        title=clean_title(rec[5]),
                        arch_technique="cascaded PLL:Type-I CPPLL+SSPLL(w/t AFC)",
                        oscillator="LC",
                        int_frac="Fractional-N",
                        f_ref_mhz="100.0",
                        f_center_ghz="99.100",
                        f_min_ghz="93.4",
                        f_max_ghz="104.8",
                        tuning_range_pct=f"{100*(104.8-93.4)/99.1:.2f}",
                        power_mw="57.0",
                        pn_raw="-85.75/-85.53(I)@1M, -106.63/-105.55(I)@10M",
                        pn_1mhz_dbc_hz="-85.75",
                        ref_spur_dbc="-43.83",
                        process_nm="65.0",
                        area_mm2="0.8755",
                        quality_flag="f_center_derived_midpoint;csv_shift_repaired;web_verified_authors",
                        venues_all="TMTT",
                        n_sources="2",
                    )
                    raw_rows.append(d)
                    repaired.append("TMTT 2019 NTU 93.4-104.8 GHz Cascaded PLL")
                    continue
                # Shifted Row B: TVLSI 2022 Lianxi Liu CPPLL (extra comma before title)
                if rec[1] == "TVLSI" and rec[2] == "2022" and "Lianxi Liu" in rec[3]:
                    d = {k: "" for k in FIELDS}
                    d.update(
                        topic="PLL",
                        venue="TVLSI",
                        year="2022",
                        authors="Lianxi Liu",
                        institution="Xidian University",
                        title=clean_title(rec[6]),
                        arch_technique="CPPLL",
                        oscillator="LC",
                        f_ref_mhz="40.0",
                        f_center_ghz="2.55",
                        f_min_ghz="2.24",
                        f_max_ghz="2.85",
                        tuning_range_pct="23.92",
                        power_mw="2.62",
                        vdd_v="0.8",
                        pn_raw="-123.97@1MHz",
                        pn_1mhz_dbc_hz="-123.97",
                        ref_spur_dbc="-89.4",
                        process_nm="180.0",
                        area_mm2="1.15",
                        notes="Class-C LC VCO with dual-mixed loops; ref spur -89.4 dBc @ 40 MHz offset",
                        quality_flag="csv_shift_repaired;web_verified_osc_refspur",
                        venues_all="TVLSI",
                        n_sources="1",
                    )
                    raw_rows.append(d)
                    repaired.append("TVLSI 2022 Lianxi Liu 2.55 GHz CPPLL")
                    continue
                raise ValueError(f"Unexpected 35-col row at {idx}: {rec[:8]}")
            elif len(rec) != 34:
                raise ValueError(f"Unexpected {len(rec)}-col row at {idx}: {rec[:8]}")
            raw_rows.append(dict(zip(FIELDS, rec)))

    # Clean titles & flag non-PLL rows
    for r in raw_rows:
        old_t = r["title"]
        new_t = clean_title(old_t)
        if new_t != old_t:
            r["title"] = new_t
            titles_cleaned += 1
        if r["topic"] == "PLL":
            tl = r["title"].lower()
            if any(re.search(pat, tl) for pat in NON_PLL_PATTERNS):
                before = r["quality_flag"]
                add_flag(r, "non_pll_excluded")
                if r["quality_flag"] != before:
                    non_pll_flagged += 1

    # Write clean CSV
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(raw_rows)

    # Rebuild SQLite cleanly to keep exact row parity
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute(f"CREATE TABLE designs ({','.join(chr(34)+c+chr(34) for c in FIELDS)})")
    con.executemany(
        f"INSERT INTO designs VALUES ({','.join('?'*len(FIELDS))})",
        [[r[c] if r[c] != "" else None for c in FIELDS] for r in raw_rows],
    )
    con.commit()
    con.close()

    print(f"Repaired {len(repaired)} shifted rows: {repaired}")
    print(f"Cleaned {titles_cleaned} titles; flagged {non_pll_flagged} new non-PLL rows.")
    print(f"Total rows written to CSV & SQLite: {len(raw_rows)}")

if __name__ == "__main__":
    repair()
