#!/usr/bin/env python3
"""Supplement missing data points from verifiable in-record sources:
  - title-embedded metrics (strict patterns, flagged *_title_sourced)
  - deterministic field derivations (tuning-range midpoint & %, PN@1MHz parsed,
    unambiguous oscillator type, fractional/integer-N label)
  - FoM_JP recompute whenever power_mw & jitter_fs are present
Run after apply_corrections.py. Idempotent; never overwrites populated values
(except recomputing FoM_JP when missing or drifted >0.05 dB)."""
import csv
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data/pll_vco_unified.csv"
DB = ROOT / "data/pll_survey_unified.sqlite"

RING_RE = re.compile(
    r"\b(ring[- ]?vco|ring[- ]?osc(?:illator)?|ring[- ]?based|ring[- ]sampling|"
    r"ro[- ]based|single[- ]ro|gated[- ]ring|\bgro\b|ring[- ]dco|ring pll|"
    r"inverter[- ]based\s+(?:osc|vco|dco)|inductorless)\b",
    re.I,
)
LC_RE = re.compile(
    r"\b(lc[- ]?vco|lc[- ]?tank|lc[- ]?dco|lc[- ]?osc(?:illator)?|lc[- ]?based|lc\s+pll|"
    r"class[- ][fcd]\s+(?:vco|dco|osc)|qvco|quadrature\s+vco|\brtwo\b|"
    r"rotary[- ]traveling|dual[- ]resonator|transformer[- ]based.{0,25}(?:vco|dco|osc))\b",
    re.I,
)
FRAC_RE = re.compile(r"\b(fractional|frac[- ]?n|delta[- ]?sigma|\bdsm\b|fmcw)\b|ΔΣ|Δ-Σ|ΣΔ|∑Δ", re.I)
INT_RE = re.compile(r"\b(integer[- ]?n|int[- ]?n)\b", re.I)


def flag(r: dict, f: str) -> None:
    cur = [x for x in (r.get("quality_flag") or "").split(";") if x]
    if f not in cur:
        cur.append(f)
    r["quality_flag"] = ";".join(cur)


def num(v):
    try:
        s = str(v).strip().replace("−", "-")
        return float(s) if s not in ("", "-", "None", "nan") else None
    except ValueError:
        return None


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    fields = list(rows[0].keys())
    gains = {}

    def gain(k):
        gains[k] = gains.get(k, 0) + 1

    for r in rows:
        if r["topic"] != "PLL":
            continue
        t = r["title"]
        ctx = f"{t} {r.get('arch_technique','')} {r.get('notes','')}"

        # 1. Jitter from title
        if not r["jitter_fs"]:
            m = re.search(r"(\d+(?:\.\d+)?)\s*-?\s*(fs|ps)(?:rms|RMS)?\b(?!\s*/)", t)
            if m and re.search(r"jitter", t[max(0, m.start() - 35):m.end() + 35], re.I):
                v = float(m.group(1)) * (1000 if m.group(2).lower() == "ps" else 1)
                if 5 < v < 1e6:
                    r["jitter_fs"] = f"{v:g}"
                    flag(r, "jitter_title_sourced")
                    gain("jitter_fs")

        # 2. Power from title (guard mW/GHz)
        if not r["power_mw"]:
            m = re.search(r"(\d+(?:\.\d+)?)\s*-?\s*(mW|µW|uW)\b(?!/GHz)", t)
            if m:
                v = float(m.group(1)) / (1000 if m.group(2) in ("µW", "uW") else 1)
                if 0.001 < v < 5000:
                    r["power_mw"] = f"{v:g}"
                    flag(r, "power_title_sourced")
                    gain("power_mw")

        # 3. Process node from title
        if not r["process_nm"]:
            m = re.search(r"\b(\d{2,3})\s*-?\s*nm\b", t)
            if m and 7 <= int(m.group(1)) <= 350:
                r["process_nm"] = m.group(1)
                flag(r, "process_title_sourced")
                gain("process_nm")
            else:
                m2 = re.search(r"\b(0\.\d{1,2})\s*-?\s*[μµ]m\b", t)
                if m2:
                    nm = round(float(m2.group(1)) * 1000)
                    if 65 <= nm <= 500:
                        r["process_nm"] = str(nm)
                        flag(r, "process_title_sourced")
                        gain("process_nm")

        # 4. Area from title
        if not r["area_mm2"]:
            m = re.search(r"(\d+(?:\.\d+)?)\s*-?\s*mm(?:2|²|\^2)", t)
            if m and 0.001 < float(m.group(1)) < 100:
                r["area_mm2"] = m.group(1)
                flag(r, "area_title_sourced")
                gain("area_mm2")

        # 5. Reference spur from title (handle optional dropped minus sign)
        if not r["ref_spur_dbc"]:
            m = (
                re.search(r"([−-]?\d+(?:\.\d+)?)\s*-?\s*dBc\b[^.,;]{0,20}reference[- ]spur", t, re.I)
                or re.search(r"reference[- ]spur[^.,;]{0,20}([−-]?\d+(?:\.\d+)?)\s*-?\s*dBc\b", t, re.I)
            )
            if m:
                v = -abs(float(m.group(1).replace("−", "-")))
                if -130 < v < -10:
                    r["ref_spur_dbc"] = f"{v:g}"
                    flag(r, "ref_spur_title_sourced")
                    gain("ref_spur_dbc")

        # 6. Fractional spur from title
        if not r["frac_spur_dbc"]:
            m = (
                re.search(r"([−-]?\d+(?:\.\d+)?)\s*-?\s*dBc\b[^.,;]{0,25}(?:in[- ]band\s+)?fractional[- ]spur", t, re.I)
                or re.search(r"fractional[- ]spur[^.,;]{0,25}([−-]?\d+(?:\.\d+)?)\s*-?\s*dBc\b", t, re.I)
            )
            if m:
                v = -abs(float(m.group(1).replace("−", "-")))
                if -130 < v < -10:
                    r["frac_spur_dbc"] = f"{v:g}"
                    flag(r, "frac_spur_title_sourced")
                    gain("frac_spur_dbc")

        # 7. Output frequency range & center from title (guard BW/ref/chirp-slope)
        if not r["f_center_ghz"]:
            if r["f_min_ghz"] and r["f_max_ghz"]:
                lo, hi = num(r["f_min_ghz"]), num(r["f_max_ghz"])
                if lo and hi and 0 < lo < hi:
                    r["f_center_ghz"] = f"{(lo + hi) / 2:.3f}"
                    flag(r, "f_center_derived_midpoint")
                    gain("f_center_ghz")
            else:
                mr = re.search(
                    r"\b(\d+(?:\.\d+)?)\s*(?:[-–]|to|-to-)\s*(\d+(?:\.\d+)?)\s*-?\s*(GHz|MHz)\b(?!\s*/)",
                    t,
                    re.I,
                )
                if mr:
                    lo, hi = float(mr.group(1)), float(mr.group(2))
                    unit = mr.group(3).lower()
                    before = t[max(0, mr.start() - 18):mr.start()].lower()
                    after = t[mr.end():mr.end() + 18].lower()
                    if not re.search(r"(ref|bw|bandwidth|offset|chirp|slope|if\s*$)", before + " " + after):
                        if unit == "mhz":
                            lo, hi = lo / 1000.0, hi / 1000.0
                        if 0.01 < lo < hi < 400:
                            if not r["f_min_ghz"]:
                                r["f_min_ghz"] = f"{lo:g}"
                            if not r["f_max_ghz"]:
                                r["f_max_ghz"] = f"{hi:g}"
                            r["f_center_ghz"] = f"{(lo + hi) / 2:.3f}"
                            flag(r, "f_center_title_sourced")
                            gain("f_center_ghz")
                else:
                    # Single carrier frequency (must be GHz or >=50 MHz with no ref/bw/offset/slope)
                    for ms in re.finditer(r"\b(\d+(?:\.\d+)?)\s*-?\s*(GHz|MHz)\b(?!\s*/)", t, re.I):
                        val = float(ms.group(1))
                        unit = ms.group(2).lower()
                        after = t[ms.end():ms.end() + 22].lower()
                        before = t[max(0, ms.start() - 16):ms.start()].lower()
                        if re.search(r"ref|reference|bw|bandwidth|offset|chirp|slope|crystal|xo|step|resolution", before + " " + after):
                            continue
                        ghz = val / 1000.0 if unit == "mhz" else val
                        if 0.05 <= ghz <= 400:
                            r["f_center_ghz"] = f"{ghz:g}"
                            flag(r, "f_center_title_sourced")
                            gain("f_center_ghz")
                            break

        # 8. Tuning range (%) derived from f_min, f_max, f_center
        if not r["tuning_range_pct"]:
            lo, hi = num(r["f_min_ghz"]), num(r["f_max_ghz"])
            fc = num(r["f_center_ghz"])
            if lo and hi and 0 < lo < hi:
                fc_use = fc if (fc and lo <= fc <= hi) else (lo + hi) / 2.0
                pct = 100.0 * (hi - lo) / fc_use
                if 0 < pct < 200:
                    r["tuning_range_pct"] = f"{pct:.2f}"
                    flag(r, "tuning_pct_derived")
                    gain("tuning_range_pct")

        # 9. Oscillator type (strictly unambiguous text match)
        if not r["oscillator"]:
            has_ring = bool(RING_RE.search(ctx))
            has_lc = bool(LC_RE.search(ctx))
            if has_ring and not has_lc:
                r["oscillator"] = "Ring"
                flag(r, "oscillator_inferred_text")
                gain("oscillator")
            elif has_lc and not has_ring:
                r["oscillator"] = "LC"
                flag(r, "oscillator_inferred_text")
                gain("oscillator")

        # 10. Int/Frac label
        if not r["int_frac"]:
            if num(r["frac_spur_dbc"]) is not None or FRAC_RE.search(f"{t} {r.get('arch_technique','')}"):
                r["int_frac"] = "Fractional-N"
                flag(r, "int_frac_inferred")
                gain("int_frac")
            elif INT_RE.search(f"{t} {r.get('arch_technique','')}"):
                r["int_frac"] = "Integer-N"
                flag(r, "int_frac_inferred")
                gain("int_frac")

        # 11. Parse PN@1MHz from pn_raw
        if not r["pn_1mhz_dbc_hz"] and r["pn_raw"]:
            mp = re.search(
                r"([−-]\d+(?:\.\d+)?)(?:\s*/\s*[−-]\d+(?:\.\d+)?)?\s*(?:\([IQ]\))?\s*(?:dBc(?:/Hz)?)?\s*@\s*1\s*M(?:Hz)?\b",
                r["pn_raw"],
                re.I,
            )
            if mp:
                v = float(mp.group(1).replace("−", "-"))
                if -175 < v < -60:
                    r["pn_1mhz_dbc_hz"] = f"{v:g}"
                    flag(r, "pn_1mhz_parsed")
                    gain("pn_1mhz_dbc_hz")

        # 12. Recompute FoM_JP when missing or drifted >0.05 dB
        p, j = num(r["power_mw"]), num(r["jitter_fs"])
        if p and j and p > 0 and j > 0:
            calc = round(10.0 * math.log10(p * (j * 1e-15) ** 2), 2)
            cur_fom = num(r["fom_jp_db"])
            if cur_fom is None or abs(cur_fom - calc) > 0.05:
                r["fom_jp_db"] = f"{calc:.2f}"
                gain("fom_jp_db")

    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute(f"CREATE TABLE designs ({','.join(chr(34)+c+chr(34) for c in fields)})")
    con.executemany(
        f"INSERT INTO designs VALUES ({','.join('?'*len(fields))})",
        [[r[c] if r[c] != "" else None for c in fields] for r in rows],
    )
    con.commit()
    con.close()

    print("gains:", gains)
    pll = [r for r in rows if r["topic"] == "PLL"]
    for k in (
        "power_mw", "jitter_fs", "fom_jp_db", "area_mm2", "process_nm",
        "oscillator", "int_frac", "f_center_ghz", "tuning_range_pct",
        "frac_spur_dbc", "ref_spur_dbc", "pn_1mhz_dbc_hz",
    ):
        n = sum(1 for r in pll if r[k])
        print(f"  {k:20s}: {n:4d}/{len(pll)} ({100*n/len(pll):5.1f}%)")


if __name__ == "__main__":
    main()
