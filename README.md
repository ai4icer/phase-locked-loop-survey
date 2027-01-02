# Phase-Locked Loop (PLL) Survey — 1,205 Silicon PLL Designs (2003–2026)

A repository of published silicon phase-locked loops (PLLs) — charge-pump,
fractional-N, all-digital (ADPLL), sub-sampling, injection-locked,
bang-bang, MDLL and cascaded architectures — with performance comparison
graphs over power, jitter, fractional/reference spur, FoM, area, process
and architecture family. The database is living: it is updated weekly with
new publications, and every entry carries provenance.

Inspired by the [ETH-EECIS PLL Survey](https://github.com/ETH-EECIS/PLL-Survey)'s
comparison-plot visual language and the Michigan WICS Ultra-Low-Power Radio
Survey's database-first methodology.
Project page: https://ai4icer.github.io/phase-locked-loop-survey/ · Blog: https://ai4icerblog.ai.studio/ · Accompanying 11-page IEEE JSSC-style review paper: [paper/pll-survey.pdf](paper/pll-survey.pdf)
(preprint, not peer reviewed).

**[Explore PLL Atlas](https://ai4icer.github.io/phase-locked-loop-survey/)** — interactive Power–Jitter frontier, architecture families, a benchmark-your-design studio (comparable-set selection, recommended literature, paper-ready figure/caption/LaTeX/BibTeX export) and a searchable database of all 1,205 PLLs + 90 VCOs. Chinese edition: [PLL Atlas 锁相环图谱](https://ai4icer.github.io/phase-locked-loop-survey/zh/). Static [survey figures](https://ai4icer.github.io/phase-locked-loop-survey/survey.html) remain available.

**Headline findings**
- Median jitter–power FoM improved ~23 dB from 2010 (−227 dB) to
  2025–2026 (−250 dB); the frontier saturates near −263 dB.
- Sub-sampling loops hold the best median FoM (−248.1 dB); digital loops
  dominate volume (350 designs); ring oscillators keep gaining share
  despite a 12.4 dB median FoM deficit to LC tanks (−248.4 vs. −236.0 dB).
- Reporting audit: jitter integration bandwidth stated for only **5%** of
  designs, fractional spurs 18%, reference spurs 26%.
- Data hygiene: 2 column-shifted CSV rows repaired, 76 markup-corrupted
  titles cleaned, 5 non-PLL entries flagged (`non_pll_excluded`), and 6
  exact duplicates merged; documented in `docs/verification-report.md`.

### Power vs. Jitter
(ETH-EECIS style: X = Integrated Jitter, Y = Power Consumption; color = PD-architecture type;
bubble size = active area; filled = LC, hollow = Ring; circle = Fractional-N, square = Integer-N;
diagonals = constant FoM.)
![Power vs. Jitter](figures/Power_Jitter.svg)

👉 Also see the [2020–2026 zoom view (ETH-EECIS window)](figures/Power_Jitter_2020plus.svg) ([PNG](figures/Power_Jitter_2020plus.png)).

### Fractional Spur vs. FoM
(ETH-EECIS style: X = FoM, Y = Fractional Spur; circle = LC, square = Ring; bubble size = active area.)
![Fractional Spur vs. FoM](figures/Spur_FOM.svg)

### Jitter vs. Fractional Spur
(ETH-EECIS style: X = Fractional Spur, Y = Integrated Jitter; circle = LC, square = Ring; dashed line = minimum Ring-Osc jitter.)
![Jitter vs. Fractional Spur](figures/Jitter_Spur.svg)

### FoM by Architecture Family
![FoM by family](figures/fig7_fom_category.png)

### FoM Trend by Year
![FoM by year](figures/fig3_fom_year.png)

### Architecture Share by Era
![Architecture share](figures/fig6_arch_era.png)

### What the Literature Reports
![Reporting rates](figures/fig4_reporting.png)

More figures (spur frontier, LC vs. ring, tuning range, area vs. node,
venue coverage, family trajectories, and paper figures) are in [figures/](figures/).

## Compare your design
**Web (recommended):** open [PLL Atlas → Benchmark your design](https://ai4icer.github.io/phase-locked-loop-survey/#compare),
describe your architecture (family, LC/ring, integer/fractional-N, band,
process, reference, application) and metrics. Instead of plotting you
against all 1,205 PLLs, Atlas scores every published design for
comparability to yours — oscillator type and integer/fractional-N weigh
most, then family/tags, frequency band, multiplication ratio N, process,
tuning range, application, spur availability and recency; NR fields earn
neutral credit — and selects a comparable set (score ≥ 62/100, relaxed
stepwise to at least 30 designs). You get your percentile and rank inside
that set (plus family-wide and database-wide), the frontier to beat, three
recommended-literature lists (most comparable / frontier / closest
neighbors, each with why-it-is-comparable chips), an anti-cherry-picking
audit of the best excluded papers, and paper-ready exports: SVG/PNG figure
(IEEE single/double column), suggested caption stating the selection
criteria, LaTeX comparison table, BibTeX, comparable-set CSV and a share
link. Everything runs locally in your browser; your design data is never
uploaded.

**CLI:** plot your own PLL against the database as a hollow red star, ETH-EECIS style:

```bash
python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72 --name "Example design"
# Optional filters/encodings: --area 0.15 --osc LC --since 2020 --outdir figures
# Writes compare_power_jitter.svg/.png, compare_spur_fom.svg/.png, compare_jitter_spur.svg/.png
```

![Example comparison](figures/compare_power_jitter.svg)

Or open `data/pll_survey_workbook.xlsx` (WICS-style workbook: Readme,
master table with live FoM formulas and per-family helper columns,
chart tab) and filter the master tab — charts re-plot from the filter.

## Data
- `data/pll_vco_unified.csv` and `data/pll_survey_unified.sqlite` — 1,205 PLL + 90 VCO designs,
  missing = empty (NR), never imputed.
- `data/pll_survey_workbook.xlsx` — spreadsheet version with formulas.
- `data/verified_backfill_2020_2026.csv` — web-verified recent completions with source URLs.
- FoM_JP is recomputed uniformly: `10*log10[P(mW) * (jitter_rms/1s)^2]` dB.
  Normalized FoM_N values are kept separate in `notes`, never mixed in.
- Jitter integration band is stated for ~5% of entries; treat FoM as a
  diffusion metric, not a strict ranking.

### Data item guide
- Simulated-only (29), pure-DLL (9), and non-PLL ADC/CDR/sensor entries (5)
  are flagged in `quality_flag` (`dll_not_pll`, `non_pll_excluded`) and
  excluded from plots; filter them out for comparisons.
- Integer-N PLLs have empty fractional spur — that is correct, not missing.
- ETH-EECIS classifications (`[ETH-type: ...]`), title-sourced/derived values
  (`*_title_sourced`, `f_center_derived_midpoint`, `tuning_pct_derived`,
  `oscillator_inferred_text`, `int_frac_inferred`, `pn_1mhz_parsed`), and
  web-verified completions (`web_verified`) are explicitly flagged; see
  `docs/verification-report.md`.
- Conference-to-journal extensions keep all venues in `venues_all`;
  statistics count the primary venue once.

## Current status
Coverage by venue (collection scope, updated weekly):

| Publication | Designs | Years |
|-------------|---------|-------|
| JSSC | 211 | 2009–2026 |
| ISSCC | 202 | 2005–2026 |
| TCAS-I | 101 | 2008–2022 |
| A-SSCC | 100 | 2005–2025 |
| CICC | 100 | 2007–2026 |
| VLSI | 92 | 2003–2025 |
| RFIC | 91 | 2003–2025 |
| ESSCIRC | 87 | 2005–2025 |
| ISCAS | 81 | 2007–2021 |
| TCAS-II | 55 | 2006–2022 |
| TMTT | 38 | 2008–2025 |
| TVLSI | 34 | 2009–2025 |
| DAC | 3 | 2003–2021 |

If you see a missing paper, please open an issue and it will be handled.

## Sources & attribution
1. Author-curated spreadsheet collection (1,002 designs, 2003–2022).
2. Web-supplemented recent papers (`data/enrichment_2023plus.csv` and
   `data/verified_backfill_2020_2026.csv`, with URLs).
3. **ETH-EECIS PLL Survey** by Parham Davami and Taekwang Jang (MIT
   License) — all 3 CSVs (`pll_data.csv`, `pll_data_republished.csv`,
   `pll_data_uncategorized.csv`) merged losslessly with `[ETH-type]`
   classification tags, oscillator/tuning/int-frac metadata, and visual
   plot alignment. Please cite their survey too:
   https://github.com/ETH-EECIS/PLL-Survey

## Cite this survey
It is free and permissively licensed; we kindly ask you to reference it in
your work to encourage further contributions.

```bibtex
@misc{pllsurvey2026,
  author = {ai4icer},
  title = {{Phase}-{Locked} {Loop} {(PLL)} {Survey}: 1,205 Silicon PLL Designs (2003--2026)},
  howpublished = {\url{https://github.com/ai4icer/phase-locked-loop-survey}},
  year = {2026},
}
```

## Reproduce
```bash
python3 scripts/repair_csv.py           # fix shifted rows, markup, non-PLL flags
python3 scripts/merge_eth_survey.py     # lossless merge of all 3 ETH-EECIS CSVs
python3 scripts/apply_corrections.py    # verified corrections, dedup & backfill
python3 scripts/supplement_missing.py   # title-sourced & deterministic derivations
python3 scripts/make_eth_plots.py       # ETH-EECIS-style SVG/PNG comparison plots
python3 scripts/redraw_figures.py       # 16 publication figures (9 distinct colors)
python3 scripts/make_jssc_schematics.py # 6 CAD-grade vector circuit & taxonomy plates
python3 scripts/make_paper_figures.py   # 7 multi-panel quantitative paper figures
python3 scripts/make_workbook.py        # WICS-style workbook
python3 scripts/verify_database.py --offline  # offline consistency + parity check
python3 scripts/build_atlas.py        # regenerate PLL Atlas pages (index.html + zh/index.html) from CSV (run after weekly enrichment)
```

## Contributions
This repo needs **YOU**. With your collaboration we can make this survey
more impactful. Please:
1. Make a branch like `ENH/additional_references` (tags: `FEAT` for a new
   comparison graph, `ENH` for additional references, `BUG` for correcting
   something wrong — even here!).
2. Open a pull request to main; it will be merged after a compatibility
   review (provenance required for every new data point).
3. Your name will be added to the contributors list for future citations.

If you face a bug or need a feature but don't have the bandwidth to
implement it yourself, open an issue with a description and it will be
handled by the contributors.

## License
Code: MIT. Data: CC-BY 4.0, except ETH-EECIS-derived entries under MIT
(attribution above). Paper is a preprint, not peer reviewed.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=ai4icer/phase-locked-loop-survey&type=Date)](https://star-history.com/#ai4icer/phase-locked-loop-survey&Date)
