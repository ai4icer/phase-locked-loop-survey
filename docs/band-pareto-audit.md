# Integration-band-labelled subset: strict Pareto check — 2026-12-15

Question: the paper's frontier and median claims rest mostly on jitter
values whose integration band was not recorded (band reporting rate
5.3%). Does the picture change if we keep only entries whose band is
recorded?

## Method

- Source: `data/processed/pll_vco_unified.csv` at commit `f3a3ea1`
  (1,196 PLL entries).
- Clean subset, same definition as `scripts/redraw_figures.py`:
  exclude simulated results, pure DLLs (`dll_not_pll`) and
  FoM-suspect rows. Of these, 594 entries report both power and
  jitter; 62 of them (10.4%) also record an integration band.
- FoM_JP recomputed uniformly as in the paper:
  `10*log10[P(mW) * (jitter_s)^2]` dB.
- Band labels are taken as recorded; no conversion between bands is
  attempted. A few labels are ambiguous as recorded (e.g. `0.1-100M`,
  `0.01-50M`, one `10k-20k`); none of these sits on any frontier
  below, so they do not affect the conclusions.

## Headline result: no cherry-picking signal

| Subset | n | Median FoM (dB) | Best FoM (dB) | Median jitter (fs) | Median power (mW) |
|---|---|---|---|---|---|
| Band recorded | 62 | −240.6 | −263.1 | 333 | 10.0 |
| Band not recorded | 532 | −240.5 | −263.3 | 296 | 10.2 |

The two subsets are statistically indistinguishable at the median,
and the best band-labelled FoM (−263.1 dB, VLSI 2021, 20.3 fs at
12.0 mW, 10 kHz–100 MHz) essentially coincides with the overall best
(−263.3 dB, RFIC 2014, band not recorded). Two of the five best FoM
entries overall carry a recorded band. So the paper's frontier
saturation claim is not an artefact of unlabelled bands — at least
not in the direction of flattering the frontier.

## Pareto frontier of the band-labelled subset (power vs. jitter)

| Year | Venue | Power (mW) | Jitter (fs) | Band | FoM (dB) |
|---|---|---|---|---|---|
| 2019 | VLSI | 0.17 | 2,150 | 10k–10M | −241.1 |
| 2009 | RFIC | 0.75 | 1,400 | 1k–40M | −238.3 |
| 2018 | VLSI | 0.93 | 174 | 10k–100M | −255.5 |
| 2019 | RFIC | 2.5 | 47.4 | 0.1k–40M | −262.5 |
| 2021 | VLSI | 12.0 | 20.3 | 10k–100M | −263.1 |

## Same-band frontiers (strictly comparable subsets)

Only four bands have ≥7 entries. Within-band Pareto sets:

- **10k–100M (n=12, median FoM −242.4 dB):** 2018 VLSI 0.93 mW/174 fs
  (−255.5); 2010 VLSI 2.5 mW/160 fs (−251.9); 2022 TVLSI
  10.11 mW/51.7 fs (−255.7); 2021 VLSI 12.0 mW/20.3 fs (−263.1).
- **1k–100M (n=9, median −247.1 dB):** 2013 TCAS-II 3.66 mW/123 fs
  (−252.5); 2020 ISSCC 18.0 mW/58.2 fs (−252.2).
- **10k–10M (n=8, median −232.2 dB):** frontier endpoints 0.17 mW/2,150 fs
  → 2.4 mW/292 fs (−246.9, RFIC 2021). Narrower upper limit, visibly
  worse FoM — a reminder that band choice alone moves FoM by ~10 dB
  at the median between these two groups.
- **1k–40M (n=7, median −239.3 dB):** frontier endpoints 0.75 mW/1,400 fs → 7.53 mW/64.9 fs
  (−255.0, TVLSI 2022).

## Caveats

- The band-labelled subset is **not representative**: VLSI supplies
  21/62 entries, JSSC only 2, and just 2 entries are from 2023 or
  later (vs. 153 in the full database). It can audit the frontier
  claim; it cannot support era or venue trends.
- Era medians within the subset (2010–14: −243.5 dB, n=8; 2015–19:
  −239.8, n=24; 2020–26: −241.7, n=28) show no diffusion trend —
  consistent with the subset being a reporting-practice sample, not a
  performance sample. Do not quote these as trend evidence.
- Band labels come from the source spreadsheets and abstract-level
  enrichment; they have not each been re-verified against full text.

## Suggested paper sentence (appendix / reporting-audit section)

> Restricting to the 62 entries (10.4% of those reporting power and
> jitter) whose integration band is recorded leaves the picture
> unchanged: median FoM −240.6 dB vs. −240.5 dB for unlabelled
> entries, and a best FoM of −263.1 dB (10 kHz–100 MHz) vs. −263.3 dB
> overall. The frontier is therefore not an artefact of unlabelled
> integration bands, although the labelled subset is venue- and
> era-skewed (21/62 VLSI; 2/62 from 2023+) and cannot support trend
> claims of its own.

Figure: `pll-band-pareto-2026-12-15.png` (band-labelled points by
band over the unlabelled cloud, with the labelled-subset Pareto
frontier).
