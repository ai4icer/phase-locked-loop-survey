# WICS Ultra-Low Power Radio Survey sheet — systematic study

Source: public Google Sheet (Wentzloff, Univ. of Michigan), exported xlsx
analyzed 2026-12-15. 16 tabs: Readme, Radio Publications (244 rows x 39
cols), 10 chart sheets, Commercial Radios (50 rows), Report Configuration,
plus a stray analytics tab.

## Layout / arrangement
- Readme first: title, maintainer + email, exact citation to use,
  filter-view instructions, acknowledgements, funding. The citation block
  is the growth engine: reuse is free, attribution is specified.
- One master data tab; every chart is its own tab named by the question it
  answers ("P vs S - Frequency", "SIR vs. P - All Points",
  "Modulation Histogram"). One tab = one question.
- Commercial parts in a separate tab with datasheet links — academic and
  commercial never mixed in one table.
- Master tab: freeze top row, auto-filter over full range, title column
  very wide (83), ID/year/venue first, then title/abstract/author/
  affiliation/DOI, then technical columns grouped: frequency/modulation/
  standard/coherence, performance (datarate, sensitivity, normalized
  sensitivity, power, SIR), implementation (VDD, process, node).
- Header style is plain: bold 10pt, no fill. No conditional formatting,
  no data validation, no tab colors. The discipline is in the schema,
  not the decoration.

## Schema discipline
- Units in every header: FREQUENCY [MHz], POWER [uW], DATARATE [kb/s].
- Derived columns are live formulas, never pasted values:
  normalized sensitivity = R - 10*LOG10(Q), energy/bit = P/datarate,
  DOI as HYPERLINK formula.
- Helper columns at the right (Sub-GHz / 1-3GHz / 3-10GHz / Coherent /
  Non-Coherent / All Radios / UM-WICS) use IF formulas to split one
  column into per-series columns so charts plot grouped series directly
  from the sheet. Filtering the master tab re-plots everything.
- Two-level taxonomy: MODULATION (detailed) + MODULATION SIMPLE
  (collapsed for plotting); Coherent? as a binary axis. Detailed for
  record, simple for charts.
- Abstract column (51% filled) makes the sheet self-documenting.

## Completeness (244 rows)
Core identity ~98% (ID/year/venue/title), frequency 96%, power 95%,
process 95%, node 94%, modulation 92-93%, author 89%, affiliation 84%,
datarate/sensitivity 83%, normalized sensitivity 73% (formula),
energy/bit 75% (formula), VDD 63%, DOI 59%, abstract 51%, SIR 35%,
standard 14%, bands 7%, comment 6%, sleep power 1%, architecture 0%
(dead column never filled).

Lessons: (1) completeness follows a gradient — identity > headline
metric > implementation > secondary metric; secondary metrics (SIR 35%)
are where reporting discipline fails, same as fractional spur (18%) and
integration band (5%) in our PLL corpus. (2) Formula-derived columns
have completeness bounded by their inputs, automatically consistent.
(3) Dead columns (Architecture 0%, Sleep Power 1%) show schema drift;
prune or backfill. (4) DOI only 59% — provenance is the weakest part;
our corpus does better with per-row sources but worse on DOI itself.
(5) Venue concentration (ISSCC 95 + RFIC 53 of 244) is a selection
statement, same as ours.

## What we adopted for the PLL workbook
Readme with citation + filter instructions; master tab with units in
headers, freeze + filter, grouped columns; FoM as live formula;
per-family helper columns for chart series; two-level taxonomy
(family detailed / family simple); separate VCO tab; chart tab(s)
named by question. Improvements over WICS: DOI/source column kept,
quality flags column, no dead columns, completeness stated in Readme.
