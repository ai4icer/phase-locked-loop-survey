---
title: Phase-Locked Loop (PLL) Survey
---

# Phase-Locked Loop (PLL) Survey — 1,205 Silicon PLL Designs (2003–2026)

A living survey database of silicon phase-locked loops across 13 venues
(ISSCC, JSSC, VLSI, RFIC, CICC, ESSCIRC, A-SSCC, TCAS-I/II, TMTT, ISCAS,
TVLSI, DAC), updated weekly. Charge-pump, fractional-N, all-digital
(ADPLL), sub-sampling, injection-locked, bang-bang, MDLL and cascaded
architectures, with uniformly recomputed jitter–power FoM.

- **Interactive explorer**: [PLL Atlas](index.html) — searchable database, Power–Jitter frontier, compare your design
- **Database & code**: [github.com/ai4icer/phase-locked-loop-survey](https://github.com/ai4icer/phase-locked-loop-survey)
- **11-page IEEE JSSC-style review paper** (preprint): [paper/pll-survey.pdf](paper/pll-survey.pdf)
- **Spreadsheet**: [data/pll_survey_workbook.xlsx](data/pll_survey_workbook.xlsx)
- **Blog**: [IC 与 AI 笔记](https://ai4icer.github.io/blog/)

## Headline findings
- Median FoM improved ~23 dB from 2010 (−227 dB) to 2025–2026 (−250 dB);
  the frontier saturates near −263 dB.
- Sub-sampling loops hold the best median FoM (−248.1 dB); ring oscillators
  trail LC tanks by 12.4 dB (−248.4 vs. −236.0 dB).
- Reporting audit: jitter integration band stated for only 5% of designs,
  fractional spurs 18%, reference spurs 26%.

### Power vs. Jitter
![Power vs. Jitter](figures/Power_Jitter.svg)

See also the [2020–2026 zoom view (ETH-EECIS window)](figures/Power_Jitter_2020plus.svg).

### Fractional Spur vs. FoM
![Fractional Spur vs. FoM](figures/Spur_FOM.svg)

### Jitter vs. Fractional Spur
![Jitter vs. Fractional Spur](figures/Jitter_Spur.svg)

### Survey Analytics
![FoM by family](figures/fig7_fom_category.png)
![FoM trend](figures/fig3_fom_year.png)
![Architecture share](figures/fig6_arch_era.png)
![Reporting rates](figures/fig4_reporting.png)

Compare your own design: `python3 scripts/compare_my_design.py --power 5 --jitter 80 --spur -72 --name "My PLL"`

Data CC-BY 4.0 (ETH-EECIS subset MIT, Davami & Jang); code MIT.
