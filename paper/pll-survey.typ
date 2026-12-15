#set page(paper: "us-letter", margin: (x: 0.75in, y: 0.8in),
  footer: align(center)[PREPRINT — not peer reviewed. Dataset: github.com/ai4icer/pll-survey])
#set text(font: "Libertinus Serif", size: 10pt)
#set par(justify: true, leading: 0.62em)
#show heading: it => block(above: 1.1em, below: 0.6em)[#text(size: 11pt, weight: "bold")[#it.body]]

#align(center)[
  #text(size: 17pt, weight: "bold")[A Structured Survey of Phase-Locked Loops, 2003–2026:\
  1,197 Designs, Unified Figures of Merit, and a Reporting Audit]
  #v(0.6em)
  #text(size: 11pt)[ai4icer]
  #v(0.3em)
  #text(size: 9pt, style: "italic")[Preprint, December 2026. Code MIT; data CC-BY 4.0 (ETH-EECIS subset MIT, see Acknowledgments).]
]
#v(0.8em)

#columns(2, gutter: 0.25in)[
#block(fill: luma(245), inset: 8pt)[
*Abstract* — Phase-locked loops (PLLs) underpin modern wireline, wireless, and
clocking systems, yet rapid architectural diversification across sub-sampling,
fractional-$N$, digital, and bang-bang topologies complicates cross-paper
benchmarking. Inspired by the methodology of the Michigan WICS Ultra-Low-Power
Radio Survey, we present a structured survey and unified dataset of 1,197 PLL
publications spanning 2003–2026 across 13 archival venues. The corpus integrates
three sources: an author-curated spreadsheet collection (1,002 designs,
2003–2022), 26 web-supplemented recent papers, and 169 additional entries from
the ETH-EECIS PLL Survey of Davami and Jang. All figures of merit are recomputed
from raw parameters under one definition. The median jitter–power FoM improves
from about −227 dB in 2010 to about −250 dB in 2025–2026, while the best
reported FoM saturates near −263 dB. A reporting audit finds severe gaps:
jitter integration bandwidth is stated for only 5% of designs, fractional spurs
for 18%, and reference spurs for 24%. We document a unit-mixing failure mode
(ps entered as fs) that distorts FoM by 60 dB, and release the dataset with
reproducible cleaning scripts as a living benchmark.

*Index Terms* — phase-locked loop, fractional-N, sub-sampling PLL, ADPLL,
jitter, figure of merit, survey, benchmarking.

*摘要* — 本文整合 2003–2026 年 13 个 venue 的 1,197 篇 PLL 设计，统一重算
FoM 并审计报告完整性：抖动积分带报告率仅 5%，分数杂散 18%；中位 FoM 由
2010 年约 −227 dB 改善至 2025–2026 年约 −250 dB。数据集与清洗脚本开源，
作为持续更新的基准。
]

= Introduction
Every radio, SerDes link, and SoC clock domain depends on a PLL, and the design
space has fragmented: charge-pump, sub-sampling, injection-locked, bang-bang,
and all-digital loops now compete on jitter, spurs, power, area, and lock time
simultaneously. Single-paper comparison tables, each with its own FoM definition
and cherry-picked predecessors, cannot show where the field actually stands.

Following the database-first philosophy of the Michigan WICS Ultra-Low-Power
Radio Survey — where the paper is a snapshot of a living, public table — we
build a unified PLL corpus and ask three questions. (i) How have jitter, power,
and their trade-off evolved over two decades? (ii) Which metrics do papers
actually report, and which comparisons are therefore impossible? (iii) How
fragile are survey conclusions to transcription and unit errors?

= Corpus and Methodology
The corpus merges three sources. First, an author-curated collection of
spreadsheets (3,336 titled records) covering ISSCC, JSSC, TCAS-I/II, TMTT,
ISCAS, CICC, VLSI, RFIC, ESSCIRC, A-SSCC, TVLSI, and DAC, deduplicated by
normalized title into 1,002 PLL designs (2003–2022) plus 90 VCO entries kept
separately. Second, 26 recent papers (2023–2026) added from public abstracts.
Third, the ETH-EECIS PLL Survey (Davami and Jang, MIT-licensed), whose 229
entries contributed 169 new designs and filled missing fields in 45 existing
ones. The final corpus holds 1,197 PLL designs; Fig. 5 shows the venue mix
(JSSC 209, ISSCC 203, TCAS-I 105, A-SSCC 100, CICC 98, VLSI 93, RFIC 91,
ESSCIRC 87, ISCAS 81, TCAS-II 55, TMTT 38, TVLSI 34, DAC 3). Conference-to-journal
extensions are retained with all venues listed; statistics count the primary
venue once. Simulated-only results (29) and pure DLLs (9) are flagged and
excluded from performance plots. Missing values are recorded as not reported
(NR) and never imputed.

All jitter–power figures of merit are recomputed as
$ "FoM"_"JP" = 10 log_10 [ P("mW") dot (sigma_"rms" / 1"s")^2 ] $ dB,
because the source tables use at least three incompatible definitions (including
swapped FoM\*/FoM\*\* conventions and reference-frequency-normalized variants).
Normalized $"FoM"_N$ values from ETH-EECIS are stored separately and never mixed
with $"FoM"_"JP"$.

= The Power–Jitter Frontier
Fig. 1 plots power against rms jitter for the 579 designs reporting both, with
constant-FoM diagonals. Two facts stand out. First, the *median* design has
improved dramatically: median $"FoM"_"JP"$ moves from −227 dB (2010) through
−241 dB (2019) to −250 dB (2025–2026), a 23 dB generational gain driven by
DTC-assisted fractional-$N$ digital PLLs, sub-sampling detectors, and
reference-oversampling techniques (Fig. 3). Second, the *frontier* has
saturated: the best FoM in each year has hovered between −258 and −263 dB since
2014, with the corpus best at −263.3 dB (2014 RFIC 60-GHz sub-sampling
synthesizer, 12 fs at 32.8 mW) and −263.1 dB (2021 VLSI 19-GHz PLL, 20.3 fs at
12 mW). Recent highlights push absolute jitter rather than FoM: 15.8 fs at
13 GHz with −98.5 dBc reference spur (ISSCC 2025), 32.1 fs sub-sampling PLL
with −100.6 dBc reference spur (A-SSCC 2024), and a 63.3 fs PLL–crystal
co-design whose −255.2 dB FoM honestly includes the crystal oscillator's power
and noise (ISSCC 2025) — a reporting practice we recommend adopting.

#figure(image("fig1_power_jitter.png", width: 100%),
  caption: [Power vs. rms jitter, 579 of 1,197 designs. Diagonals are constant
  $"FoM"_"JP"$. Jitter integration bands are mostly unstated (see Sec. IV), so
  points are indicative, not a strict ranking.])
#figure(image("fig3_fom_year.png", width: 100%),
  caption: [Best and median $"FoM"_"JP"$ per year (years with $>=3$ computable
  designs). The median improves ~23 dB from 2010 to 2026; the frontier saturates
  near −263 dB.])

= A Reporting Audit
Fig. 4 is, in our view, the most important result. Process (81%) and power
(78%) are usually stated, but jitter appears in only 51% of entries, output
frequency in 39%, reference spur in 24%, fractional spur in 18%, and the jitter
integration bandwidth in just 5%. Fig. 2 can therefore include only 186 designs
(16%) that report both jitter and fractional spur. Without integration bounds,
two "100 fs" claims can differ by the reference-noise contribution alone;
without worst-case (near-integer channel) fractional spurs, fractional-$N$
comparisons reward papers that measured at benign channels. The field's
benchmarking bottleneck is no longer circuit performance but reporting
completeness.

#figure(image("fig4_reporting.png", width: 100%),
  caption: [Reporting rates across 1,197 designs. The metrics needed for fair
  comparison — integration band and spurs — are the least reported.])
#figure(image("fig2_jitter_spur.png", width: 100%),
  caption: [Jitter vs. fractional spur for the 186 designs reporting both.])

= Failure Modes: A 60 dB Cautionary Tale
Auditing 41 flagged entries (implausible FoM or simulated) exposed a systematic
error: in one source table, rms jitter values in picoseconds (e.g., 26.8 ps for
a 2016 TVLSI ADPLL, verified against the paper) were entered in a column parsed
as femtoseconds, understating FoM by exactly 60 dB and fabricating a −286 dB
"record". Eleven entries were corrected and flagged; one negative-power parse
error was removed. Any survey that recomputes FoM must sanity-check units
against physical plausibility (we flag FoM $< -265$ dB) and verify outliers
against the original paper before drawing frontier conclusions.

= Discussion and Recommendations
We recommend a minimum reporting checklist for PLL papers: (1) rms jitter with
integration bounds and whether reference noise is included or de-embedded;
(2) worst-case fractional spur over channels, including near-integer offsets;
(3) reference spur; (4) power breakdown stating whether dividers, buffers, and
the reference oscillator are included; (5) the exact FoM formula. For surveys,
we recommend database-first publication: versioned data, per-entry provenance,
explicit NR, unified recomputation, and outlier audits — the practices that
made the WICS radio survey a community reference.

Limitations: the corpus reflects its sources' collection scope, not the field's
full output; abstract-level additions may miss metrics stated only in full text;
and jitter values without integration bands limit strict ranking. The dataset is
maintained as a living benchmark with weekly enrichment, so these gaps should
narrow over time.

= Conclusion
Across 1,197 PLL designs from 2003 to 2026, the typical design improved by
~23 dB in jitter–power FoM while the frontier saturated near −263 dB. The
binding constraint on further progress in *comparability* is reporting:
integration bands and spurs are missing in the large majority of papers. We
release the corpus, cleaning scripts, and figure code to support reproducible,
apples-to-apples PLL benchmarking.

#figure(image("fig5_venues.png", width: 100%),
  caption: [Corpus composition by primary venue.])

*Acknowledgments* — Methodology inspired by the Michigan WICS Ultra-Low-Power
Radio Survey (Wentzloff group). 169 designs and field completions derive from
the ETH-EECIS PLL Survey by Parham Davami and Taekwang Jang (MIT License);
please cite their survey when using those entries.

*References (selected)* — [1] Michigan WICS, "Ultra-Low Power Radio Survey,"
Univ. of Michigan. [2] P. Davami and T. Jang, "Phase-Locked Loops (PLL)
Performance Survey," ETH-EECIS, 2025. [3] Dataset and code:
github.com/ai4icer/pll-survey. Full per-design provenance (source file or URL)
is stored in the released CSV/SQLite.
]
