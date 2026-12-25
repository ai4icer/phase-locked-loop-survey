#!/usr/bin/env python3
"""Merge ALL 3 ETH-EECIS PLL-Survey CSVs (MIT, Davami & Jang) losslessly:
  1. Papers/pll_data.csv (main published designs)
  2. Papers/pll_data_republished.csv (conference precursors -> backfill matches,
     fold venue into venues_all, never duplicate)
  3. Papers/pll_data_uncategorized.csv (backfill matched PLL; check VCO)
Preserves exact ETH PhaseDetector-Architecture tag in notes as [ETH-type: ...]
and converts ETH TuningPercent (decimal ratio) to percentage correctly.
Idempotent."""
import csv
import math
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNI = ROOT / "data/pll_vco_unified.csv"
DB = ROOT / "data/pll_survey_unified.sqlite"
ETH_DIR = ROOT / "data/external/eth-eecis-pll-survey/Papers"


def strip_markup(t: str) -> str:
    t = re.sub(r"^\s*\d+\.\d+\s+", "", str(t))
    t = t.replace("μ", "u").replace("µ", "u").replace("−", "-")
    t = re.sub(r"\\(?:text|mathrm|mathbf)\s*", "", t)
    t = t.replace("O.4V", "0.4V")  # known ISSCC'23 ULV-SS-PLL typo
    return t


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9]", "", strip_markup(t).lower())


def tokens(t: str) -> set:
    return set(re.findall(r"[a-z0-9]+", strip_markup(t).lower())) - {
        "a", "an", "the", "in", "of", "for", "with", "and", "to", "on", "by", "using", "based",
    }


def num(v):
    if v is None:
        return None
    s = str(v).strip().replace("−", "-")
    if s in ("", "-", "nan", "NaN", "NR"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def add_flag(r: dict, flag: str) -> None:
    cur = [x for x in (r.get("quality_flag") or "").split(";") if x]
    if flag not in cur:
        cur.append(flag)
    r["quality_flag"] = ";".join(cur)


def parse_proc(proc: str):
    m = re.match(r"(.+?)'(\d{2})", (proc or "").strip())
    if not m:
        return (proc or "").strip(), ""
    venue = m.group(1).strip()
    venue = {"ESSERC": "ESSCIRC", "ASSCC": "A-SSCC"}.get(venue, venue)
    return venue, str(2000 + int(m.group(2)))


def add_venue(r: dict, venue: str) -> None:
    if not venue:
        return
    vs = [x.strip() for x in (r.get("venues_all") or "").split(";") if x.strip()]
    if venue not in vs:
        vs.append(venue)
        r["venues_all"] = ";".join(vs)


def eth_type_str(e: dict) -> str:
    pd_s = (e.get("PhaseDetector") or "").strip()
    ar_s = (e.get("Architecture") or "").strip()
    if pd_s and ar_s:
        return f"{pd_s}-{ar_s}"
    return pd_s or ar_s


def append_note_kv(r: dict, tag: str) -> None:
    if not tag or tag in (r.get("notes") or ""):
        return
    r["notes"] = ((r.get("notes") or "").strip() + "; " + tag).strip("; ")


def fill_from_eth(r: dict, e: dict, is_repub: bool = False) -> bool:
    changed = False
    mapping = [
        ("Power", "power_mw"),
        ("Jitter", "jitter_fs"),
        ("FracSpur", "frac_spur_dbc"),
        ("Area", "area_mm2"),
        ("Tech", "process_nm"),
        ("Fref", "f_ref_mhz"),
        ("Fout", "f_center_ghz"),
        ("FOM", "fom_reported_db"),
    ]
    for ek, uk in mapping:
        v = num(e.get(ek))
        if v is not None and (r.get(uk) in ("", None)):
            r[uk] = f"{v:g}"
            changed = True

    osc = (e.get("Oscillator") or "").strip()
    if osc in ("LC", "Ring") and not r.get("oscillator"):
        r["oscillator"] = osc
        changed = True

    # Per ETH-EECIS README: Integer PLLs have empty fractional spur column
    # For republished or main entries, only set Integer-N if title doesn't say fractional
    if not r.get("int_frac"):
        fsp = num(e.get("FracSpur"))
        tl = (e.get("Name") or r.get("title") or "").lower()
        if fsp is not None or re.search(r"fractional|frac-n|\bdsm\b|delta-?sigma|fmcw", tl):
            r["int_frac"] = "Fractional-N"
        else:
            r["int_frac"] = "Integer-N"
        changed = True

    # TuningRange (GHz) and TuningPercent (DECIMAL RATIO in ETH, e.g. 0.16 -> 16%)
    tr = num(e.get("TuningRange"))
    fout = num(e.get("Fout")) or num(r.get("f_center_ghz"))
    tp = num(e.get("TuningPercent"))
    if tr is not None and tr > 0 and fout is not None and fout > 0:
        fmin = round(fout - tr / 2.0, 4)
        fmax = round(fout + tr / 2.0, 4)
        if fmin > 0 and not r.get("f_min_ghz"):
            r["f_min_ghz"] = f"{fmin:g}"
            changed = True
        if fmax > 0 and not r.get("f_max_ghz"):
            r["f_max_ghz"] = f"{fmax:g}"
            changed = True
        if not r.get("tuning_range_pct"):
            pct = round(100.0 * tr / fout, 2)
            if 0 < pct < 200:
                r["tuning_range_pct"] = f"{pct:g}"
                changed = True
    elif tp is not None and tp > 0 and not r.get("tuning_range_pct"):
        pct = round(100.0 * tp, 2) if tp <= 2.0 else round(tp, 2)
        if 0 < pct < 200:
            r["tuning_range_pct"] = f"{pct:g}"
            changed = True

    # Preserve ETH PhaseDetector-Architecture classification for 1:1 plotting
    etype = eth_type_str(e)
    if etype and "[ETH-type:" not in (r.get("notes") or ""):
        append_note_kv(r, f"[ETH-type: {etype}]")
        changed = True
    if not r.get("arch_technique") and etype:
        r["arch_technique"] = ", ".join(x for x in [e.get("Architecture"), e.get("PhaseDetector")] if x)
        changed = True

    # Preserve FOM_N, N, URL
    for fld in ("FOM_N", "N"):
        val = (e.get(fld) or "").strip()
        if val and val != "-" and f"{fld}=" not in (r.get("notes") or ""):
            append_note_kv(r, f"{fld}={val}")
    url = (e.get("URL") or "").strip()
    if url.startswith("http") and url not in (r.get("notes") or ""):
        append_note_kv(r, f"URL={url}")

    # Recompute FoM_JP when possible
    p, j = num(r.get("power_mw")), num(r.get("jitter_fs"))
    if p and j and p > 0 and j > 0:
        calc = f"{10.0 * math.log10(p * (j * 1e-15) ** 2):.2f}"
        if not r.get("fom_jp_db"):
            r["fom_jp_db"] = calc
            changed = True

    if changed:
        add_flag(r, "eth_eecis_survey_mit")
        if is_repub:
            add_flag(r, "eth_republished_backfill")
    return changed


def find_match(e: dict, by_title: dict, rows: list):
    k = norm(e.get("Name", ""))
    if k in by_title:
        return by_title[k]
    venue, year = parse_proc(e.get("Proceedings", ""))
    etoks = tokens(e.get("Name", ""))
    if not etoks:
        return None
    best, best_sc = None, 0.0
    for r in rows:
        if r["topic"] != "PLL":
            continue
        if venue and r["venue"] == venue and year and str(r["year"]) == year:
            rtoks = tokens(r["title"])
            if not rtoks:
                continue
            ov = len(etoks & rtoks) / min(len(etoks), len(rtoks))
            if ov >= 0.72 and ov > best_sc:
                best, best_sc = r, ov
    return best


def main():
    rows = list(csv.DictReader(open(UNI, encoding="utf-8")))
    fields = list(rows[0].keys())
    by_title = {norm(r["title"]): r for r in rows if r["topic"] == "PLL"}

    added = filled_main = filled_repub = filled_unc = skipped = 0
    repub_unmatched = []

    # 1. Main pll_data.csv
    eth_main = list(csv.DictReader(open(ETH_DIR / "pll_data.csv", encoding="utf-8-sig")))
    for e in eth_main:
        title = (e.get("Name") or "").strip()
        if not title or e.get("Proceedings") == "Ours":
            skipped += 1
            continue
        venue, year = parse_proc(e.get("Proceedings", ""))
        exist = find_match(e, by_title, rows)
        if exist is not None:
            if fill_from_eth(exist, e, is_repub=False):
                filled_main += 1
            continue
        r = {f: "" for f in fields}
        r.update(
            topic="PLL",
            venue=venue,
            year=year,
            title=title,
            authors=(e.get("Authors") or "")[:300],
            venues_all=venue,
            n_sources="1",
            quality_flag="eth_eecis_survey_mit",
        )
        fill_from_eth(r, e, is_repub=False)
        rows.append(r)
        by_title[norm(title)] = r
        added += 1

    # 2. Republished conference precursors (backfill existing rows ONLY; never duplicate!)
    eth_repub = list(csv.DictReader(open(ETH_DIR / "pll_data_republished.csv", encoding="utf-8-sig")))
    for e in eth_repub:
        title = (e.get("Name") or "").strip()
        if not title:
            continue
        venue, year = parse_proc(e.get("Proceedings", ""))
        exist = find_match(e, by_title, rows)
        if exist is not None:
            if fill_from_eth(exist, e, is_repub=True):
                filled_repub += 1
            add_venue(exist, venue)
        else:
            repub_unmatched.append((e.get("Proceedings"), title[:75]))

    # 3. Uncategorized (backfill matches; inspect VCO entry)
    eth_unc = list(csv.DictReader(open(ETH_DIR / "pll_data_uncategorized.csv", encoding="utf-8-sig")))
    for e in eth_unc:
        title = (e.get("Name") or "").strip()
        if not title:
            continue
        exist = find_match(e, by_title, rows)
        if exist is not None:
            if fill_from_eth(exist, e, is_repub=False):
                filled_unc += 1
        else:
            print("Uncategorized not in PLL corpus (kept separate):", e.get("Proceedings"), title[:75])

    rows.sort(key=lambda r: (r["topic"], int(r["year"] or 0), r["title"]))
    with open(UNI, "w", newline="", encoding="utf-8") as f:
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

    pll = [r for r in rows if r["topic"] == "PLL"]
    print(f"ETH main {len(eth_main)}: added={added}, filled={filled_main}, skipped={skipped}")
    print(f"ETH republished {len(eth_repub)}: filled={filled_repub}, unmatched(likely JSSC-covered)={len(repub_unmatched)}")
    for u in repub_unmatched:
        print("  repub_skip:", u[0], u[1])
    print(f"ETH uncategorized {len(eth_unc)}: filled={filled_unc}")
    print(f"Total rows={len(rows)}, PLL={len(pll)}, with [ETH-type:]={sum(1 for r in pll if '[ETH-type:' in r['notes'])}")


if __name__ == "__main__":
    main()
