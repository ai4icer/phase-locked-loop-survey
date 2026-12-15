# PLL Survey — 1,197 Phase-Locked Loop Designs (2003–2026)

A structured, living survey database of phase-locked loops across 13 venues
(ISSCC, JSSC, TCAS-I/II, TMTT, ISCAS, CICC, VLSI, RFIC, ESSCIRC, A-SSCC,
TVLSI, DAC), inspired by the Michigan WICS Ultra-Low-Power Radio Survey's
database-first methodology.

**Headline findings** (see [paper](paper/pll-survey.pdf), preprint):
- Median jitter–power FoM improved ~23 dB from 2010 (−227 dB) to 2025–2026 (−250 dB);
  the frontier saturates near −263 dB.
- Reporting audit: jitter integration bandwidth stated for only **5%** of designs,
  fractional spurs 18%, reference spurs 24%.
- A ps/fs unit-mixing failure mode distorts FoM by 60 dB — documented and corrected.

![Power vs jitter](figures/fig1_power_jitter.png)
![Reporting rates](figures/fig4_reporting.png)

## Data
- `data/pll_vco_unified.csv` / `.sqlite` — 1,197 PLL + 90 VCO designs, per-entry
  provenance in `sources`, missing = empty (NR), never imputed.
- FoM_JP is recomputed uniformly: `10*log10[P(mW) * (jitter_rms/1s)^2]` dB.
  Normalized FoM_N values are kept separate in `notes`.
- Simulated-only (29) and pure-DLL (9) entries are flagged and excluded from plots.

## Sources & attribution
1. Author-curated spreadsheet collection (1,002 designs, 2003–2022).
2. Web-supplemented recent papers (`data/enrichment_2023plus.csv`, with URLs).
3. **ETH-EECIS PLL Survey** by Parham Davami and Taekwang Jang (MIT License) —
   169 added designs + 45 field completions. Please cite their survey:
   https://github.com/ETH-EECIS/PLL-Survey

## Reproduce
```bash
python3 scripts/build_unified.py        # spreadsheets -> unified DB
python3 scripts/append_enrichment.py    # + web enrichment
python3 scripts/merge_eth_survey.py     # + ETH-EECIS survey
python3 scripts/make_figures.py         # paper figures
```

## License
Code: MIT. Data: CC-BY 4.0, except ETH-EECIS-derived entries under MIT
(attribution above). Paper is a preprint, not peer reviewed.

## 中文简介
2003–2026 年 13 个 venue 共 1,197 篇 PLL 设计的统一调研数据库：FoM 统一
重算、缺失写 NR、每条带出处。核心发现：中位 FoM 二十年改善约 23 dB，
但抖动积分带报告率仅 5%、分数杂散 18%。论文见 `paper/pll-survey.pdf`
（英文正文 + 中文摘要，预印本）。欢迎 issue/PR 补充新论文。
