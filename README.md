# Phase-Locked Loop (PLL) Survey — 1,196 Silicon PLL Designs (2003–2026)

A repository of published silicon phase-locked loops (PLLs) — charge-pump,
fractional-N, all-digital (ADPLL), sub-sampling, injection-locked,
bang-bang, MDLL and cascaded architectures — with performance comparison
graphs over power, jitter, fractional/reference spur, FoM, area, process
and architecture family. The database is living: it is updated weekly with
new publications, and every entry carries provenance.

Inspired by the Michigan WICS Ultra-Low-Power Radio Survey's database-first
methodology and the ETH-EECIS PLL Survey's comparison-plot workflow.
Project page: https://ai4icer.github.io/phase-locked-loop-survey/ · Blog: https://karing-node.duckdns.org:8443/ · Accompanying 20-page review paper: [paper/pll-survey.pdf](paper/pll-survey.pdf)
(preprint, not peer reviewed).

**Headline findings**
- Median jitter–power FoM improved ~23 dB from 2010 (−227 dB) to
  2025–2026 (−250 dB); the frontier saturates near −263 dB.
- Sub-sampling loops hold the best median FoM (−248 dB); digital loops
  dominate volume (352 designs); ring oscillators keep gaining share
  despite a 12 dB median FoM deficit to LC tanks.
- Reporting audit: jitter integration bandwidth stated for only **5%** of
  designs, fractional spurs 18%, reference spurs 24%.
- A ps/fs unit-mixing failure mode distorts FoM by 60 dB — documented,
  corrected, and screened for in `scripts/verify_database.py`.

### Power vs. Jitter
(Color = architecture family; diagonals are constant FoM. The highlighted
star in the comparison example below shows how to benchmark your design.)
![Power vs jitter](figures/fig1_power_jitter.png)

### Jitter vs. Fractional Spur
![Jitter vs fractional spur](figures/fig2_jitter_spur.png)

### FoM by Architecture Family
![FoM by family](figures/fig7_fom_category.png)

### FoM Trend by Year
![FoM by year](figures/fig3_fom_year.png)

### Architecture Share by Era
![Architecture share](figures/fig6_arch_era.png)

### What the Literature Reports
![Reporting rates](figures/fig4_reporting.png)

More figures (spur frontier, LC vs. ring, tuning range, area vs. node,
venue coverage, family trajectories) are in [figures/](figures/).

## Compare your design
Plot your own PLL against the database (red star), ETH-EECIS style:

```bash
python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72 --name "My PLL"
# writes compare_power_jitter.png, compare_jitter_spur.png, compare_spur_fom.png
```

![Example comparison](figures/compare_power_jitter.png)

Or open `data/pll_survey_workbook.xlsx` (WICS-style workbook: Readme,
master table with live FoM formulas and per-family helper columns,
chart tab) and filter the master tab — charts re-plot from the filter.

## Data
- `data/pll_vco_unified.csv` / `.sqlite` — 1,196 PLL + 90 VCO designs,
  per-entry provenance in `sources`, missing = empty (NR), never imputed.
- `data/pll_survey_workbook.xlsx` — spreadsheet version with formulas.
- FoM_JP is recomputed uniformly: `10*log10[P(mW) * (jitter_rms/1s)^2]` dB.
  Normalized FoM_N values are kept separate in `notes`, never mixed in.
- Jitter integration band is stated for ~5% of entries; treat FoM as a
  diffusion metric, not a strict ranking.

### Data item guide
- Simulated-only (29) and pure-DLL (9) entries are flagged in
  `quality_flag` and excluded from plots; filter them out for comparisons.
- Integer-N PLLs have empty fractional spur — that is correct, not missing.
- Title-sourced and derived values are flagged (`*_title_sourced`,
  `f_center_derived_midpoint`); verified corrections are flagged and
  documented in `docs/verification-report.md`.
- Conference-to-journal extensions keep all venues in `venues_all`;
  statistics count the primary venue once.

## Current status
Coverage by venue (collection scope, updated weekly):

| Publication | Designs | Years |
|-------------|---------|-------|
| JSSC | 209 | 2009–2026 |
| ISSCC | 202 | 2005–2026 |
| TCAS-I | 105 | 2008–2022 |
| A-SSCC | 100 | 2005–2025 |
| CICC | 98 | 2007–2025 |
| VLSI | 93 | 2003–2025 |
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
2. Web-supplemented recent papers (`data/enrichment_2023plus.csv`, with URLs).
3. **ETH-EECIS PLL Survey** by Parham Davami and Taekwang Jang (MIT
   License) — 169 added designs + 45 field completions. Please cite their
   survey too: https://github.com/ETH-EECIS/PLL-Survey

## Cite this survey
It is free and permissively licensed; we kindly ask you to reference it in
your work to encourage further contributions.

```bibtex
@misc{pllsurvey2026,
  author = {ai4icer},
  title = {{Phase}-{Locked} {Loop} {(PLL)} {Survey}: 1,196 Silicon PLL Designs (2003--2026)},
  howpublished = {\url{https://github.com/ai4icer/phase-locked-loop-survey}},
  year = {2026},
}
```

## Reproduce
```bash
python3 scripts/build_unified.py        # spreadsheets -> unified DB
python3 scripts/append_enrichment.py    # + web enrichment
python3 scripts/merge_eth_survey.py     # + ETH-EECIS survey
python3 scripts/apply_corrections.py    # verified metric corrections
python3 scripts/supplement_missing.py   # title-sourced/derived fill-ins
python3 scripts/redraw_figures.py       # publication figures
python3 scripts/make_workbook.py        # WICS-style workbook
python3 scripts/verify_database.py      # consistency + Crossref check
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

If you face a bug or need a feature but don't have the bandwidth, open an
issue with a description and it will be handled by the contributors.

## License
Code: MIT. Data: CC-BY 4.0, except ETH-EECIS-derived entries under MIT
(attribution above). Paper is a preprint, not peer reviewed.
