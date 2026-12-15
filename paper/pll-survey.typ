#set page(paper: "us-letter", margin: (x: 0.75in, y: 0.8in),
  footer: align(center)[PREPRINT — not peer reviewed. Dataset: github.com/ai4icer/pll-survey])
#set text(font: "Libertinus Serif", size: 10pt)
#set par(justify: true, leading: 0.62em)
#show heading: it => block(above: 1.1em, below: 0.6em)[#text(size: 11pt, weight: "bold")[#it.body]]

#align(center)[
  #text(size: 17pt, weight: "bold")[A Century of Phase-Locked Loops:\
  From Huygens' Pendulums to Femtosecond Synthesis]
  #v(0.5em)
  #text(size: 11pt)[ai4icer]
  #v(0.3em)
  #text(size: 9pt, style: "italic")[Preprint, December 2026. A structured survey of 1,197 PLL designs (2003–2026).
  Code MIT; data CC-BY 4.0 (ETH-EECIS subset MIT, see Acknowledgments).]
]
#v(0.8em)

#columns(2, gutter: 0.25in)[
#block(fill: luma(245), inset: 8pt)[
*Abstract* — The phase-locked loop (PLL) is arguably the most reused circuit
idea in electronics: a century after de Bellescize's 1932 coherent receiver,
PLLs generate every radio local oscillator, SerDes clock, and SoC timebase.
This paper reviews that century and quantifies its most recent two decades
with a unified dataset of 1,197 PLL designs from 13 venues (2003–2026),
integrating an author-curated collection, web-supplemented recent papers, and
the ETH-EECIS PLL Survey, with all figures of merit recomputed under one
definition. We trace nine architecture families — charge-pump, fractional-$N$,
all-digital, sub-sampling, injection-locked, multiplying DLL, bang-bang,
cascaded, and reference-oversampling loops — and measure each family's
trajectory. The median jitter–power FoM improved ~23 dB from 2010 (−227 dB)
to 2025–2026 (−250 dB) while the frontier saturated near −263 dB; sub-sampling
loops hold the best median FoM (−248 dB), digital loops dominate volume
(352 designs), and ring oscillators keep gaining share despite a ~12 dB FoM
deficit to LC tanks. A reporting audit finds jitter integration bandwidth
stated for only 5% of designs and fractional spurs for 18%. We close with new
structures — cascaded quantization-noise cancellation, PLL–crystal co-design,
series-resonance VCOs, supply-insensitive DTCs, cryogenic PLLs — and an
outlook toward 6G, photonics, and fully synthesized clocking.

*Index Terms* — phase-locked loop, history, fractional-N, ADPLL, sub-sampling
PLL, injection locking, bang-bang PLL, jitter, figure of merit, survey.

*摘要* — 本文回顾 PLL 一个世纪的发展（1673 年惠更斯同步现象至 2026 年
飞秒级频率合成），并以 1,197 篇统一数据库量化近二十年趋势：九大架构
分类各自的份额与 FoM 轨迹、中位 FoM 改善 23 dB、前沿饱和于 −263 dB、
报告完整性审计，以及级联量化噪声抵消、PLL-晶振协同、串联谐振 VCO、
低温 PLL 等新结构与未来展望。
]

= Introduction
Few circuit ideas have been reinvented as often as the phase-locked loop. It
has been a pendulum phenomenon, a radio receiver, a television synchronizer,
a monolithic chip, a frequency synthesizer, and — in its current incarnation —
a digitally calibrated, femtosecond-jitter clock engine whose phase detector
may be a sampler, a bang-bang comparator, or a lookup table. Each reinvention
was forced by a new application: coherent communications, color television,
cellular radios, wireline links, and now 5G/6G, AI accelerators, and quantum
processors.

This survey has two halves. The first is historical: how the loop evolved from
synchronization physics to integrated synthesis (Sec. II). The second is
quantitative: a unified corpus of 1,197 published PLL designs (2003–2026,
13 venues) used to measure, rather than assert, the field's trajectory
(Secs. III–VII). Following the database-first philosophy of the Michigan WICS
Ultra-Low-Power Radio Survey, the paper is a snapshot of a living public
dataset; every figure can be regenerated from the released CSV and scripts.

= A Century in Brief
*Synchronization before electronics.* In 1673 Huygens noticed two pendulum
clocks on a common beam locking in anti-phase — the first recorded
synchronization. Appleton analyzed oscillator entrainment in 1923, and in
1932 Henri de Bellescize published the first recognizable PLL, a homodyne
receiver whose local oscillator was phase-locked to the carrier. Television
(1940s) made the PLL a mass-market synchronizer; Costas loops (1950s) locked
to suppressed carriers for coherent communications.

*The integrated era.* Signetics' NE565 (1969) put a complete PLL on one bipolar
chip; RCA's CMOS CD4046 (1970s) made it a logic-family building block, while
Gardner's treatise gave the loop its enduring linear/nonlinear/noise theory.
Two ideas then reshaped synthesis: fractional-$N$ division with delta-sigma
modulation (1980s), breaking the integer-$N$ resolution–bandwidth trade-off,
and the CMOS charge-pump synthesizer (1990s), which put a complete radio LO
on the transceiver die.

*The digital turn.* Staszewski's all-digital PLL (2000s) replaced the charge
pump and loop filter with a time-to-digital converter (TDC) and digital
filtering, trading analog precision for portability and programmability. The
2010s attacked the in-band noise floor from three directions: sub-sampling
phase detectors that bypass divider noise multiplication, injection locking
that resets oscillator phase every reference cycle, and bang-bang detectors
with digital-to-time converters (DTCs) that cancel fractional quantization
error. The 2020s compose these primitives: cascaded loops that cancel
quantization noise between stages, reference-oversampling loops that lock to
32-kHz crystals, PLL–crystal co-designs that optimize the whole frequency
chain, and series-resonance VCOs that push oscillator FoM. Table I summarizes.

#table(columns: (auto, 1fr), inset: 4pt, stroke: 0.4pt,
  [*Era*], [*Milestone*],
  [1673], [Huygens: coupled pendulum synchronization],
  [1923/1932], [Appleton entrainment; de Bellescize PLL receiver],
  [1940s–50s], [TV sync; Costas loop; coherent communications],
  [1969/1970s], [NE565 monolithic PLL; CD4046 CMOS; Gardner theory],
  [1980s], [Fractional-$N$ + delta-sigma modulation],
  [1990s], [CMOS charge-pump synthesizers for wireless],
  [2000s], [All-digital PLL (TDC + digital loop filter)],
  [2010s], [Sub-sampling, injection-locked, bang-bang + DTC],
  [2020s], [Cascaded, reference-oversampling, PLL–XO co-design,
            series-resonance VCO, cryogenic PLL],
)
#align(center)[#text(size: 8pt)[TABLE I. A CENTURY OF PLL MILESTONES.]]

= Corpus and Methodology
The corpus merges three sources: (i) an author-curated spreadsheet collection
(3,336 titled records deduplicated to 1,002 PLL designs, 2003–2022, plus 90
VCO entries kept separately); (ii) 26 web-supplemented papers (2023–2026)
recorded at abstract level with source URLs; (iii) the ETH-EECIS PLL Survey of
Davami and Jang (MIT-licensed), contributing 169 new designs and completing
45 existing ones. The result is 1,197 PLL designs: JSSC 209, ISSCC 203,
TCAS-I 105, A-SSCC 100, CICC 98, VLSI 93, RFIC 91, ESSCIRC 87, ISCAS 81,
TCAS-II 55, TMTT 38, TVLSI 34, DAC 3 (Fig. 11). Conference-to-journal
extensions keep all venues; statistics count the primary venue once.
Simulated-only results (29) and pure DLLs (9) are flagged and excluded from
performance plots. Missing values are NR (not reported), never imputed.

Because source tables use at least three incompatible FoM definitions —
including swapped FoM\*/FoM\*\* conventions — every jitter–power FoM is
recomputed as $"FoM"_"JP" = 10 log_10 [P("mW") (sigma_"rms"/1"s")^2]$ dB.
Reference-normalized $"FoM"_N$ values are stored separately. Designs are
classified into nine families by title/technique keywords (Sec. V); the
classifier is released with the data so the taxonomy itself is auditable.

= The Frontier and the Typical Design
Fig. 1 plots power versus rms jitter for the 579 designs reporting both.
The headline is a divergence between frontier and typical: the best FoM per
year has saturated between −258 and −263 dB since 2014 (corpus best
−263.3 dB, a 2014 RFIC 60-GHz sub-sampling synthesizer at 12 fs/32.8 mW;
−263.1 dB, a 2021 VLSI 19-GHz PLL at 20.3 fs/12 mW), while the *median*
design improved from −227 dB (2010) to −250 dB (2025–2026) — a 23 dB
generational gain (Fig. 2). Absolute jitter tells the same story: best
reported jitter fell from 174 fs (2015) to 15.8 fs (2025), and median jitter
from 665 fs to 76 fs (Fig. 3). The field's progress is now less about
record-breaking hero designs than about making near-frontier performance
routine, portable, and spur-clean.

#figure(image("fig1_power_jitter.png", width: 100%),
  caption: [Power vs. rms jitter (579/1,197 designs). Diagonals: constant
  $"FoM"_"JP"$. Integration bands mostly unstated; indicative, not a ranking.])
#figure(image("fig3_fom_year.png", width: 100%),
  caption: [Best and median $"FoM"_"JP"$ per year. Median +23 dB since 2010;
  frontier saturated near −263 dB.])
#figure(image("fig9_jitter_year.png", width: 100%),
  caption: [Best and median rms jitter per year (log scale).])

= Nine Families, Nine Trajectories
Fig. 4 shows the architecture mix by era; Fig. 5 compares FoM distributions.
Keyword classification yields: ADPLL/DPLL 352, CPPLL/analog 258,
other/integer-$N$ 189, sub-sampling 137, injection-locked 76, bang-bang 65,
fractional-$N$ (other) 59, cascaded 41, MDLL 20. (Families overlap in
reality — a bang-bang fractional-$N$ DPLL with a DTC is three families at
once — the classifier assigns the most specific label.)

*Charge-pump/analog (258; median FoM −230 dB).* The 1990s workhorse is now
the volume loser: its median FoM trails by ~18 dB, squeezed by loop-filter
area, charge-pump mismatch spurs, and poor scaling. Yet its frontier remains
elite (−261.9 dB best; the 15.8 fs ISSCC 2025 record is a CPPLL with a
series-resonance VCO): analog cores survive where noise is paramount, wrapped
in digital calibration.

*Fractional-$N$ (59 + most digital loops; median −246 dB).* Delta-sigma
fractional division won the resolution war; its modern form is inseparable
from DTC-based quantization-error cancellation. The battleground moved from
jitter to worst-case fractional spur at near-integer channels (Fig. 6):
median reported fractional spur improved to roughly −60 dBc class, with
−70 dBc now demonstrated in cascaded designs.

*All-digital/digital (352; median −237 dB).* The volume winner and the
portability champion. Its median lags sub-sampling because the family spans
everything from sub-mW IoT clocks to 100-fs synthesizers; its frontier
(−258.5 dB) is set by DTC linearity and bang-bang limit cycles rather than
TDC resolution, which is why multi-bit TDCs are disappearing.

*Sub-sampling (137; median −248 dB, best −263.3 dB).* The FoM champion:
sampling the VCO waveform directly gives the highest phase-detector gain and
no divider noise multiplication. Its costs — narrow lock range, cycle slips,
reference-spur sensitivity — are now managed by auxiliary frequency loops
and digital calibration, and the family has absorbed fractional-$N$
operation via DTCs. Expect it to remain the low-jitter default.

*Injection-locked (76; median −244 dB).* Phase resetting every reference
cycle gives the fastest lock and excellent jitter at mm-wave, where dividers
are expensive. Spur/offset management via background tracking loops is the
active frontier; several W-band and 60-GHz records live here.

*MDLL (20; median −242 dB).* Reference-edge multiplexing suppresses
accumulated jitter elegantly but mismatch spurs cap purity; the family
persists in clock multiplication niches rather than synthesis.

*Bang-bang (65; median −240 dB, best −261.7 dB).* The minimalist detector:
one bit of phase information, no TDC. Nonlinear gain and limit cycles are
tamed by dithering and adaptive gain estimation; combined with
quantization-error-compensating detectors it reached 64 fs at 10.9 GHz with
−62.8 dBc fractional spur (ISSCC/JSSC 2025).

*Cascaded (41; median −243 dB).* The newest family and the fastest growing:
an integer-$N$ first stage cleans the reference, a fractional second stage
provides resolution, and shared-modulator tricks cancel quantization noise
between stages (−70.6 dBc worst-case in-band fractional spur at 96 fs,
ISSCC 2025; calibration-free 157 fs/−73 dBc, ISSCC 2026). Cascading decouples
tuning range, jitter, and spur — at area/power cost.

*Reference-oversampling.* Locking a GHz output to a 32-kHz crystal by
oversampling the reference waveform (effective comparison-rate multiplication
of 100×+) serves batteryless IoT; small in count, strategically important.

#figure(image("fig6_arch_era.png", width: 100%),
  caption: [Architecture mix by era. Digital loops take volume; sub-sampling
  and cascaded loops grow; pure analog shrinks.])
#figure(image("fig7_fom_category.png", width: 100%),
  caption: [$"FoM"_"JP"$ distribution by family (n = designs with computable FoM).
  Sub-sampling leads the median; every family has a −254 dB-or-better frontier.])
#figure(image("fig2_jitter_spur.png", width: 100%),
  caption: [Jitter vs. fractional spur (186 designs reporting both).])

= Oscillators, Process, and Parameters
LC tanks still own the FoM frontier (median −247.5 dB vs. ring −235.8 dB,
Fig. 7), but ring oscillators keep gaining share: they tune widely, scale
with digital processes, multi-phase for free, and — inside injection-locked
or MDLL topologies — their noise is reset before it accumulates. Median
process node marched from 180/130 nm in the 2000s to 28 nm and below in the
2020s, with 7-nm FinFET fractional-$N$ designs appearing by 2026; median
output frequency rose into the 5–10 GHz range with mm-wave outliers to
60 GHz and beyond; median reference frequency climbed from tens of MHz
toward 100–250 MHz as crystal and reference quality became the in-band
bottleneck; median area shrank below 0.2 mm² (Fig. 8). Spur reporting
(Fig. 9) shows reference spurs reaching the −70 to −100 dBc class in
sub-sampling designs — a direct dividend of removing the divider from the
phase comparison.

#figure(image("fig11_oscillator.png", width: 100%),
  caption: [Left: ring share among oscillator-known designs. Right: FoM
  distribution, LC vs. ring.])
#figure(image("fig8_params_year.png", width: 100%),
  caption: [Median process, output/reference frequency, and area by year.])
#figure(image("fig10_spur_year.png", width: 100%),
  caption: [Median and best reported spur levels by year.])

= New Structures to Watch
*Cascaded quantization-noise cancellation* (above) is the clearest 2020s
structural advance. *PLL–crystal co-design* (63.3 fs, −255.2 dB FoM including
XO power/noise, ISSCC 2025) reframes the optimization boundary: the reference
is part of the loop. *Series-resonance VCOs* enabled the 15.8 fs CPPLL record
with −98.5 dBc reference spur. *Supply-insensitive DTCs* (69 fs under
10 mVpp ripple, ISSCC 2026) target the real SoC environment rather than the
quiet bench. *Ultra-low-voltage loops* (0.4 V, 236 fs, 0.74 mW, ISSCC 2023)
serve energy-harvesting radios. *Cryogenic PLLs* for quantum computing
(19.4 fs-class cryo-CMOS fractional-$N$ CPPLL, JSSC 2026) open a temperature
regime where device physics, not just circuits, must be re-derived.
*Fully synthesized DPLLs* — standard-cell-only loops — trade peak FoM for
design automation, aligning PLLs with digital flows and AI-assisted
calibration.

= A Reporting Audit
Fig. 10 is the survey's cautionary core. Process (81%) and power (78%) are
usually stated; jitter appears in 51%, output frequency in 39%, reference
spur in 24%, fractional spur in 18%, and jitter integration bandwidth in
just 5%. Without integration bounds, "100 fs" claims are incomparable;
without worst-case near-integer fractional spurs, fractional-$N$ comparisons
reward benign channels. Auditing flagged entries also exposed a systematic
unit error — picosecond jitter entered as femtoseconds, fabricating a
−286 dB FoM (60 dB distortion; 11 entries corrected, verified against the
original papers). We recommend a minimum checklist: jitter with integration
bounds and reference-noise treatment; worst-case fractional and reference
spurs; power breakdown including dividers/buffers/reference; exact FoM
formula.

#figure(image("fig4_reporting.png", width: 100%),
  caption: [Reporting rates across 1,197 designs. The metrics needed for fair
  comparison are the least reported.])
#figure(image("fig5_venues.png", width: 100%),
  caption: [Corpus by primary venue, 2003–2026.])

= Outlook
Three forces will shape the next decade. *Frequency*: 6G and sensing push
carriers to mm-wave and sub-THz, where injection locking, harmonic
multiplication, and cascaded synthesis replace divider-heavy loops, and
where a 100-fs jitter budget is a smaller fraction of the period than ever.
*Integration*: chiplet and 3-D systems need distributed, deskewed,
fast-locking clocking; SerDes roadmaps demand sub-100-fs random jitter with
deterministic spur control; silicon photonics invites optoelectronic PLLs
locked to optical combs. *Intelligence*: background calibration is already
the difference between families' medians and frontiers; ML-assisted
calibration, aging/PVT compensation, and fully synthesized DPLLs will move
that advantage from hero designs to every design. The century-old loop will
keep its form — compare phase, filter, steer an oscillator — while every
block inside it is reinvented again.

= Conclusion
From Huygens' pendulums to 15.8 fs synthesis, the PLL survived by absorbing
each era's technology: tubes, bipolar, CMOS, digital signal processing, and
now calibration intelligence. Quantitatively, 2003–2026 brought a 23 dB
median FoM improvement, a saturated −263 dB frontier, sub-sampling's rise to
FoM leadership, digital loops' volume dominance, and cascaded architectures'
emergence. The binding constraint on comparability is reporting discipline.
We release the dataset and scripts as a living benchmark, updated weekly.

*Acknowledgments* — Methodology inspired by the Michigan WICS Ultra-Low-Power
Radio Survey. 169 designs and 45 field completions derive from the ETH-EECIS
PLL Survey by Parham Davami and Taekwang Jang (MIT License); cite their
survey when using those entries.

*References (selected)* — [1] H. de Bellescize, L'Onde Électrique, 1932.
[2] F. M. Gardner, Phaselock Techniques. [3] G.-C. Hsieh and J. C. Hung,
"Phase-Locked Loop Techniques — A Survey," IEEE Trans. Ind. Electron., 1996.
[4] R. B. Staszewski et al., all-digital PLL, ISSCC/JSSC 2004–2005.
[5] Michigan WICS, Ultra-Low Power Radio Survey. [6] P. Davami and T. Jang,
ETH-EECIS PLL Survey, 2025. [7] Z. Zhang, "CMOS PLLs in ISSCC 2023,"
J. Semicond., 2023. [8] Dataset/code: github.com/ai4icer/pll-survey.
Per-design provenance is stored in the released CSV/SQLite.
]
