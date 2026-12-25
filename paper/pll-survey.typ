#set page(paper: "us-letter", columns: 2, margin: (x: 0.65in, top: 0.65in, bottom: 0.7in),
  footer: align(center)[#text(size: 8pt)[PREPRINT — not peer reviewed. Dataset: github.com/ai4icer/phase-locked-loop-survey]])
#set text(font: "Liberation Serif", size: 10pt)
#set columns(gutter: 0.17in)
#set par(justify: true, leading: 0.65em, first-line-indent: 1em, spacing: 0.65em)
#set place(clearance: 10pt)
#set figure(gap: 4pt)
#show heading.where(level: 1): it => block(above: 1.2em, below: 0.7em, width: 100%)[#align(center)[#text(size: 10pt)[#smallcaps(it.body)]]]
#show heading.where(level: 2): it => block(above: 0.9em, below: 0.4em)[#text(size: 10pt, style: "italic")[#it.body]]
#set figure.caption(position: bottom)
#show figure.caption: it => block(width: 100%)[#text(size: 8pt)[#it.body]]
#show figure.where(kind: table): set figure.caption(position: top)
#set table(stroke: (x, y) => if y == 0 { (top: 0.8pt, bottom: 0.4pt) } else if y == 1 { none })

#place(top, scope: "parent", float: true)[#align(center)[
  #text(size: 22pt, hyphenate: false)[From Charge-Pump Loops to Femtosecond Synthesis:\
  Trending Silicon Phase-Locked Loop Design, 2003–2026]
  #v(1.2em)
  #text(size: 11pt)[ai4icer]
  #v(0.4em)
  #text(size: 9pt, style: "italic")[Preprint, December 2026. A structured survey of 1,195 silicon PLL designs.
  Code MIT; data CC-BY 4.0 (ETH-EECIS subset MIT, see Acknowledgments).]
]]
#v(0.5em)

#block[
#text(size: 9pt)[*Abstract*— Phase-locked loops (PLLs) sit inside every 5G/6G transceiver,
over-100-Gb/s SerDes link, high-speed data converter, and SoC clock tree, yet
the loop that does the work today barely resembles the charge-pump
synthesizer of the 1990s. In this long review we summarize how silicon PLL
design moved from the charge-pump era to femtosecond synthesis, and we try
to give the reader a big picture of each architecture family together with
the numbers behind it. The discussion is anchored to a unified dataset of
1,195 published designs from 13 venues (2003–2026), built from an
author-curated collection, recent web-supplemented papers, and the ETH-EECIS
PLL Survey, with every figure of merit recomputed under one definition. Nine
families are reviewed in turn: charge-pump, fractional-$N$, all-digital,
sub-sampling, injection-locked, multiplying-DLL, bang-bang, cascaded, and
reference-oversampling loops. The median jitter–power FoM improved 23 dB
between 2010 (−227 dB) and 2025–2026 (−250 dB) while the frontier saturated
near −263 dB; sub-sampling loops hold the best median FoM (−248 dB), digital
loops dominate volume (350 designs), and ring oscillators keep gaining share
despite a 9 dB median FoM deficit to LC tanks. A reporting audit finds the
jitter integration bandwidth stated for only 5% of designs and fractional
spurs for 18%. New structures — cascaded quantization-noise cancellation,
PLL–crystal co-design, series-resonance VCOs, supply-insensitive DTCs, and
cryogenic PLLs — together with application pull from 6G, SerDes, radar, IoT,
and quantum control, define where the field goes next. Hope you find this
paper useful for your future research and work.

*Index Terms* — phase-locked loop, charge-pump PLL, fractional-$N$, ADPLL,
sub-sampling PLL, injection locking, bang-bang PLL, DTC, jitter, spur,
figure of merit, survey.]
]

= 1. Background
With the emerging applications of 5G/6G wireless, over-100-Gb/s wireline
links, automotive radar, internet-of-things (IoT) sensing, and quantum
computing, the demand for clean on-chip clocks keeps growing. Needless to
say, a tremendous amount of new circuit design challenges appears along with
these applications. A 256-QAM receiver tolerates only tens of femtoseconds
of local-oscillator (LO) jitter before error-vector magnitude (EVM) degrades;
a 224-Gb/s PAM4 SerDes lane budgets roughly 100 fs of random jitter for its
sampling clock; an FMCW radar chirps its PLL across gigahertz and needs
sub-0.1% chirp linearity or ghost targets appear; a battery-powered IoT node
wants the whole synthesizer below a milliwatt and awake in microseconds; a
cryogenic quantum controller must lock at 4 K inside a milliwatt thermal
budget. Cutting-edge PLL architectures are the enablers for satisfying these
specifications at the same time, and it seems the research community has
answered with a new loop topology roughly every five years.

Fig. 1 summarizes representative published PLLs in the jitter–power plane,
drawn from our dataset of 1,195 silicon designs (Sec. 3). Based on the works
shown in Fig. 1, we give an overview of PLL development trends, including the
trend of architectures, the performance gap between integer-$N$ and
fractional-$N$ loops, and the gap between what is reported and what a system
designer actually needs to know. Nine architecture families are widely used:
charge-pump PLL (CPPLL), fractional-$N$ PLL, all-digital PLL (ADPLL),
sub-sampling PLL (SSPLL), injection-locked PLL (ILPLL) and clock multiplier
(ILCM), multiplying delay-locked loop (MDLL), bang-bang PLL (BBPLL),
cascaded PLL, and reference-oversampling PLL. Sections 4–12 discuss them in
historical order. Section 13 covers the critical building blocks —
oscillators and calibration. Section 14 maps application requirements,
Section 15 audits reporting practice, and Sections 16–17 discuss new
structures and draw conclusions.

One observation frames the whole paper. The best FoM reported each year has
sat between −258 and −263 dB since 2014 (Fig. 2): the frontier is saturated.
The median design, however, improved from −227 dB in 2010 to −250 dB in
2025–2026, and median jitter fell from 1,275 fs in 2010 to 76 fs in 2025. Progress in the last
decade is therefore mostly diffusion. Techniques that were records in 2014
are routine in 2025, and the interesting question for each family is not its
best point but its slope, its volume, and the bottleneck that keeps its
median where it is.

= 2. Loop Fundamentals
*Noise transfer and phase-detector gain* [13], [14], [16], [21]. In the simplified linear
phase-noise model, reference, phase-detector (PD), charge-pump, and divider
noise reach the output through a low-pass closed-loop transfer function
scaled by the division ratio $N$; oscillator noise reaches it through the
complementary high-pass function. Integrated jitter is minimized at a loop
bandwidth where the two contributions balance. It is significant to increase
the PD gain so as to suppress the in-band phase noise: detector noise
referred to the input divides by the square of PD gain, which is why the
history of low-jitter PLLs is largely a history of higher-gain detectors —
from the tri-state PFD (gain $1/2pi$), through time-amplifying detectors,
to samplers whose gain is the slope of the VCO waveform itself. Every family
in this paper is, at bottom, a different way of moving the bandwidth balance:
sub-sampling removes the $N$-multiplication of detector noise, injection
locking resets oscillator phase before noise accumulates, reference
oversampling raises the comparison rate so bandwidth can widen, and cascaded
loops let each stage strike a different balance.

*Charge-pump model and stability.* Gardner's averaged model [4] replaces the
switched PFD/charge-pump/filter combination with a phase-to-current gain
$I_"CP"/2pi$ driving the filter impedance. It holds for small phase errors
and bandwidths well below the reference rate. The type-II loop contains two
integrators — filter and VCO phase — so a stabilizing zero (a resistor in
series with the main filter capacitor) is mandatory, and a high-frequency
pole trades phase margin against reference-ripple attenuation. Where the
model fails — cycle slipping, dead zone, sampled-data lag at wide bandwidth
— modern loops add digital assistance rather than analog margin.

*Spurs.* Reference spurs come from any periodic disturbance at the reference
rate: charge-pump up/down mismatch, UP/DN timing skew, filter leakage
forcing periodic recharge, charge sharing. The control-voltage ripple
frequency-modulates the oscillator; spur level scales with ripple,
$K_"VCO"$, and inverse offset frequency. Fractional spurs appear when
delta-sigma quantization error [17], [18], folded by detector or DTC nonlinearity,
produces tones at multiples of the fractional offset — worst at near-integer
channels, where the beat falls inside the loop bandwidth and cannot be
filtered. Spur engineering is mostly linearity engineering.

*Oscillator noise.* Leeson's model captures [5], [6] LC phase noise:
$cal(L)(Delta f) prop (F k T / P_"sig") (1 + (f_0/(2 Q_L Delta f))^2)
(1 + Delta f_(1/f^3)/Delta f)$. Noise improves 6 dB per doubling of loaded
$Q$ and 3 dB per doubling of signal power until headroom limits; harmonic
shaping (class-F and relatives) [19], [22]–[26], [47] suppresses flicker upconversion by enforcing
waveform symmetry. The oscillator FoM,
$-cal(L)(Delta f) + 20 log(f_0/Delta f) - 10 log(P_"DC"/1"mW")$, reaches
185–195 dBc/Hz for silicon LC VCOs and only 155–168 for ring oscillators,
which store no reactive energy. That 20–30 dB gap is the most important
number in architecture selection: ring-based loops must win it back with
bandwidth, injection, or area.

*Figure of merit.* We use one jitter–power FoM throughout, [8]
$"FoM"_"JP" = 10 log_10 [P("mW") (sigma_"rms"/1"s")^2]$ dB (lower is
better), recomputed from raw power and jitter. Reference-normalized variants
($"FoM"_N$, crediting high multiplication) are stored separately and never
mixed in — a distinction Section 15 shows is routinely blurred.

= 3. Dataset and Methodology
Following the database-first approach of the Michigan WICS ultra-low-power
radio survey [2], we built the dataset first and wrote this paper as its
snapshot. Three sources were merged. (i) An author-curated spreadsheet
collection: 3,336 titled records across ISSCC, JSSC, TCAS-I/II, TMTT, ISCAS,
CICC, VLSI, RFIC, ESSCIRC, A-SSCC, TVLSI, and DAC, deduplicated by normalized
title into 1,002 PLL designs (2003–2022) plus 90 VCO entries kept separate.
Field priority follows schema detail; 40 numeric conflicts above 2% were
logged and resolved toward the detailed schema, never silently averaged.
(ii) Twenty-six recent papers (2023–2026) from public abstracts, each with
source URL and an abstract-level flag. (iii) The ETH-EECIS PLL Survey of
Davami and Jang [1] (MIT-licensed, 2020–2026), whose 229 entries added 169
designs and completed missing fields in 45 existing ones. The corpus holds
1,195 PLL designs: JSSC 211, ISSCC 202, TCAS-I 101, A-SSCC 100, CICC 100,
VLSI 92, RFIC 91, ESSCIRC 87, ISCAS 81, TCAS-II 55, TMTT 38, TVLSI 34, DAC 3
(Fig. 3). Conference-to-journal extensions keep all venues in a `venues_all`
field (162 designs); statistics count the primary venue once. Simulated-only
results (29) and pure DLLs (9) are flagged and excluded from performance
plots. Missing values are NR and never imputed; every entry carries
provenance, and the corpus is updated weekly [52].

Families are assigned by keyword classification over title and technique
fields, most specific label first; the classifier is released with the data.
Counts: ADPLL/DPLL 350, CPPLL/analog 258, other/integer-$N$ 187, sub-sampling
138, injection-locked 76, bang-bang 65, fractional-$N$ (other) 59, cascaded
42, MDLL 20. Overlap is real — a bang-bang fractional-$N$ DPLL is three
families at once — so family statistics are centers of gravity, not
partitions. Fig. 4 shows how family share moves across eras; Fig. 5 compares
family FoM distributions; Table 1 gathers the numbers.

#figure(placement: top, image("fig1_power_jitter.png", width: 100%),
  caption: [Fig. 1. Power vs. rms jitter for 596 of 1,195 designs (clean subset) reporting
  both. Diagonals are constant $"FoM"_"JP"$. Integration bands are mostly
  unstated (Sec. 15); read this as a trade-off surface, not a ranking.])
#figure(placement: top, image("fig3_fom_year.png", width: 100%),
  caption: [Fig. 2. Best and median $"FoM"_"JP"$ per year. Frontier saturated
  near −263 dB after 2014; median improved 24 dB, 2010–2026.])
#figure(placement: top, image("fig16_year_venue.png", width: 100%),
  caption: [Fig. 3. Corpus coverage by year and venue group (collection
  scope, not field output).])
#figure(placement: top, image("fig6_arch_era.png", width: 100%),
  caption: [Fig. 4. Architecture-family share by era. Digital and
  sub-sampling loops take share from classical analog loops.])
#figure(placement: top, image("fig7_fom_category.png", width: 100%),
  caption: [Fig. 5. $"FoM"_"JP"$ distribution by family (box: quartiles;
  points: designs). Sub-sampling leads the median; CPPLL trails it by
  18 dB.])

#block(breakable: false)[#text(size: 8.5pt)[
#table(columns: 5, inset: 4pt,
  [*Family*], [*n*], [*Median FoM*], [*Best FoM*], [*Direction*],
  [Sub-sampling], [138], [−248.1], [−263.3], [Frontier; robustness next],
  [Fractional-$N$], [59], [−245.6], [−261.0], [DTC linearity-bound],
  [Injection-locked], [76], [−243.6], [−262.7], [Spur nearly solved],
  [Cascaded], [42], [−243.5], [−261.9], [Fastest riser],
  [MDLL], [20], [−241.8], [−254.2], [Ingredient, not rival],
  [Other/int-$N$], [187], [−240.2], [−262.8], [Mixed bag],
  [Bang-bang], [65], [−240.5], [−261.7], [Efficiency winner],
  [ADPLL/DPLL], [350], [−237.2], [−258.5], [Volume winner],
  [CPPLL/analog], [258], [−229.8], [−261.9], [Robustness winner],
)
#align(center)[#text(size: 8.5pt)[Table 1. Family summary. FoM in dB, recomputed uniformly; n is the family total, median/best over the clean subset reporting power and jitter.]]
]]
#block(breakable: false)[#text(size: 8.5pt)[
#table(columns: 5, inset: 4pt,
  [*FoM (dB)*], [*Year/Venue*], [*Power*], [*Jitter*], [*Family*],
  [−263.3], [2014 RFIC], [32.8 mW], [12.0 fs], [Sub-sampling, 60 GHz],
  [−263.1], [2021 VLSI], [12.0 mW], [20.3 fs], [Sub-sampling, 19 GHz],
  [−262.8], [2023 JSSC], [12.0 mW], [20.9 fs], [Integer-$N$, 20 GHz],
  [−262.7], [2019 VLSI], [1.1 mW], [70.0 fs], [Injection-locked],
  [−262.5], [2019 RFIC], [2.5 mW], [47.4 fs], [Sub-sampling, 45 GHz],
  [−261.9], [2003 DAC], [7.0 mW], [30.5 fs], [CPPLL],
  [−261.9], [2012 A-SSCC], [11.3 mW], [24.0 fs], [Cascaded (DLL-titled)],
  [−261.7], [2009 A-SSCC], [25.2 mW], [16.4 fs], [Bang-bang (DLL-titled)],
  [−261.4], [2024 A-SSCC], [7.0 mW], [32.1 fs], [Sub-sampling, −100.6 dBc spur],
  [−261.0], [2021 RFIC], [0.96 mW], [91.0 fs], [Fractional-$N$, FBAR ref.],
)
#align(center)[#text(size: 8.5pt)[Table 2. Ten frontier designs by recomputed $"FoM"_"JP"$. Bands and definitions as reported; see Sec. 15.]]
]]

= 4. Charge-Pump PLL: The Workhorse
#figure(placement: bottom, image("diag_cppll.png", width: 100%))
Foundational analysis is Gardner [4]; representative frontier CPPLL work includes the dual-DTC time-amplifying PFD design of Ye et al. [27] and the self-biased multiplier PLL of Maneatis [28].
The CPPLL, which adopts a phase/frequency detector (PFD) with unlimited
phase and frequency detection range, is simple and robust. Thus, it is
widely used especially in industry. However, the low PFD gain, only $1/2pi$,
makes the in-band phase noise (mainly contributed by the charge pump)
difficult to suppress: a low-noise CP with large current is required, which
costs power and area, and the loop-filter capacitor — often the largest
passive on chip — scales poorly. In our corpus the CPPLL is the second
largest family (258 designs) but its median FoM, −229.8 dB (n=94), trails
every other family by 7–18 dB, and its share falls steadily across eras
(Fig. 4). Its best point, −261.9 dB, shows the topology is not incapable of
femtosecond jitter; it is simply expensive to get there.

Three techniques extended the CPPLL's life. Reference-frequency multipliers
raise the comparison rate, widening usable bandwidth and diluting CP noise.
Time-amplifying phase detectors raise effective PD gain before the CP.
Sampling and sub-sampling detectors (Sec. 7) replace the PFD altogether
while keeping the analog filter. Meanwhile the classical CPPLL absorbed
digital assistance: capacitor-bank calibration, CP mismatch trimming that
cuts static mismatch from above 5% to below 0.2% and reference spurs below
−70 to −85 dBc, and seamless sub-band switching for PVT tracking. The 2025
ISSCC 15.8-fs CPPLL at 13 GHz with −98.5 dBc reference spur is the clearest
recent proof that a well-assisted analog loop still sets records.

Evolution within the family is instructive. Early corpus CPPLLs are
integer-$N$ wireless synthesizers whose design effort went into CP matching
and filter area. The middle era adds capacitor-bank VCOs, fractional-$N$
operation, and background calibration; the recent era adds sampling
detectors, reference multipliers, and time amplification while keeping the
analog filter. At each step the topology name stayed the same and the
circuit content changed — which is why family medians move slowly even when
the family's best designs move fast. Designers evaluating a CPPLL today are
really evaluating how much digital assistance they are willing to add to it.

Actually, the CPPLL is still the most widely used architecture in industry.
The main reason is that the unlimited locking range makes it robust to any
disturbance, whereas sampling and injection-locked loops risk losing lock
and need auxiliary settling. Fast-relock techniques are narrowing that gap,
but for a product team the CPPLL's failure modes are known, its models are
closed-form, and its lock is unconditional. In summary, the CPPLL lost the
FoM race and kept the robustness race; expect it to persist wherever lock
guarantees outrank the last 10 dB of FoM, and to keep borrowing digital
calibration to stay competitive.

= 5. Fractional-$N$ Synthesis and DTC Cancellation
#figure(placement: top, image("diag_frac.png", width: 100%))
Delta-sigma fractional-$N$ synthesis originates with Perrott et al. [10], [11]; modern DTC-assisted cancellation is exemplified by Ye et al. [27] and the FBAR-driven fractional-$N$ PLL of Yang et al. [29].
Integer-$N$ synthesis forces a bad choice: fine channel resolution needs a
low reference frequency, which caps loop bandwidth and multiplies reference
noise by a large $N$. Fractional-$N$ synthesis breaks the choice by toggling
a multi-modulus divider under delta-sigma modulator (DSM) control, shaping
quantization error to high offset frequencies where the loop filters it.
Higher DSM order steepens the shaping slope but raises out-of-band noise and
risks limit cycles; insufficient dithering leaves fractional tones.

The modern answer is cancellation, not filtering. A digital-to-time
converter (DTC) delays the reference or feedback edge by the predicted
quantization error, aligning edges at the detector so the loop sees only the
residual. Effectiveness then hinges on DTC gain accuracy and linearity:
integral nonlinearity folds shaped quantization noise back in-band and
produces fractional spurs, worst near integer channels. Background LMS
calibration correlates phase error with the known DSM sequence to track DTC
gain over PVT without interrupting lock; piecewise-linear pre-distortion and
dynamic element matching attack INL. In the corpus, fractional-$N$ (other)
shows a strong median FoM of −245.6 dB (n=29) and best −261.0 dB — but only
18% of all designs report fractional spurs at all, and near-integer worst
cases are reported rarer still, so the family's true spur cost is
understated in the literature (Sec. 15).

A note on DSM order and dithering is warranted. Third-order MASH and
single-loop modulators dominate the corpus; higher order appears where
loop bandwidth is wide enough to filter the shaped noise, and disappears
where near-integer spurs dominate, because aggressive shaping folds harder
through DTC nonlinearity. Dithering trades a slightly higher noise floor
for tone suppression, a trade most wireless designs now take. The practical
frontier is therefore not modulator order but the joint optimization of
modulator, DTC range, and calibration bandwidth — a co-design problem that
papers still usually report as three separate choices.

The integer/fractional gap is closing. A decade ago fractional-$N$ loops
paid several dB of FoM and 10–20 dB of spur for their resolution; with
calibrated DTCs the FoM penalty is now within measurement and reporting
noise, and state-of-the-art fractional designs (57.3 fs at ISSCC 2024;
118 fs in 7 nm in 2026) sit on the same frontier as integer-$N$ ones. What
remains is verification burden: spur performance must be proven across all
channels, including the near-integer ones nobody puts in the abstract. In
summary, fractional-$N$ with DTC cancellation is the default synthesizer for
wireless; its frontier is set by DTC linearity and calibration convergence,
not by the DSM.

= 6. All-Digital PLL
#figure(placement: bottom, image("diag_adpll.png", width: 100%))
The ADPLL era begins with Staszewski et al. [7], [15]; later landmarks include Kim and Jeong [30] and the low-noise digital PLL of Gallucci et al. [31].
Digital PLL is getting more popular due to its scalability in advanced CMOS
and design portability between technologies. The ADPLL replaces PFD, CP, and
RC filter with a time-to-digital converter (TDC), digital loop filter, and
digitally controlled oscillator (DCO). It is the largest family in the corpus
(352 designs) and the fastest growing. Its median FoM, −237.2 dB (n=173),
sits mid-pack; its best, −258.5 dB, trails the frontier by about 5 dB. That
gap has a clear cause: for low-jitter design a high TDC resolution is
required for high PD gain, and a high-resolution TDC with low thermal and
flicker noise is usually power hungry. The first sub-50-fs TDC-based PLL
burned 56 mW doing it.

TDC architecture is therefore the family's central trade. Vernier TDCs use
two delay chains of slightly different stage delay to reach sub-gate
resolution at the cost of length, latency, and mismatch sensitivity. Gated
ring-oscillator TDCs accumulate phase only while gated, shaping quantization
noise to first order. Phase-interpolation and sub-gate schemes subdivide a
reference or DCO period; bang-bang and time-mode detectors abandon multi-bit
resolution entirely (Sec. 10). On the oscillator side, the DCO partitions
tuning into coarse, medium, and fine banks; the finest step sets frequency
quantization noise, and too coarse a step creates limit cycles that
sigma-delta dithering must break up. The digital filter adds its own
constraints: sampled-data delay erodes phase margin as bandwidth approaches
the reference rate, and accumulator truncation creates limit cycles of its
own.

Portability deserves a quantitative remark. Several corpus ADPLLs report
the same design migrated across two or three nodes with only the DCO and
TDC re-characterized, something no analog loop in the corpus claims. For
product families spanning nodes, that reuse can outweigh several dB of FoM.
The countervailing trend is hybridisation: the best recent digital loops
borrow analog gain (sampling detectors, DTCs, analog fine-tuning paths)
until the analog/digital boundary is a matter of taste. We classify by
detector and filter implementation, but readers should expect the boundary
to keep dissolving.

What the ADPLL buys with its FoM penalty is everything else: no large filter
capacitor, exact portability, programmable bandwidth and damping, two-point
modulation for polar transmitters and FMCW chirps, glitch-free frequency
slewing for DVFS, and calibration that is software. For SoC clocking, where
jitter budgets are picoseconds and area and slew matter more, it has already
won. In summary, the ADPLL is the volume architecture of the field; its
research frontier is TDC efficiency — resolution per milliwatt — and
hybrid detectors that borrow analog gain without giving up digital control.

= 7. Sub-Sampling PLL
#figure(placement: top, image("diag_sspll.png", width: 100%))
Sub-sampling was established by Gao et al. [9]; frontier points include Siriburanon et al. [32], Lee [33], Xu et al. [34], and Zhao and Razavi [35], [36].
The SSPLL adopts a sub-sampling phase detector (SSPD) to sample the VCO
output signal directly for phase detection, and thus achieves high PD gain,
as the SSPD gain equals the slope of the VCO output. There is no divider in
the phase path, so detector noise is not multiplied by $N$; in-band noise
falls by roughly $20 log N$ relative to a CPPLL at equal detector power.
The sampling PLL (SPLL) variant samples the sharp edge of a divider output,
keeping most of the gain with a much wider detection range. Thanks to the
high PD gain, SSPLLs dominate the state of the art: in our corpus they hold
the best median FoM of any family, −248.1 dB (n=105), the corpus-best
−263.3 dB, and several of the top ten points overall, including 20.3 fs at
19 GHz (2021) and 32.1 fs with −100.6 dBc reference spur (2024). The
15.8-fs 2025 design and the 20.9-fs 2023 JSSC design confirm the family
still sets the jitter frontier.

Fractional-$N$ sub-sampling is the family's active frontier. Combining
SSPD gain with DTC cancellation is natural — both operate on edge timing —
but the SSPD's narrow linear range makes quantization-error cancellation
harder to calibrate, and several recent designs use dual-loop or cascaded
arrangements to separate fractional synthesis from sub-sampling clean-up.
Where that separation is done well, fractional spurs below -70 dBc coexist
with sub-50-fs jitter; where it is not, the spur numbers in the abstract
come from friendly channels. Section 15's reporting proposal applies with
special force here.

To relax the power and area issue, digital sub-sampling PLLs (D-SSPLL/
D-SPLL) digitize the SSPD output with a low-resolution ADC — including the
1-bit bang-bang detector — sampled at the reference rate. They combine the
SSPLL's high PD gain with the DPLL's small area, achieving FoM between
−250 and −253 dB in recent reports and closing much of the analog–digital
gap. The costs of the family are known: the SSPD's linear range is a
fraction of a VCO period, so frequency lock needs an auxiliary loop or FLL;
sampling kickback and reference feedthrough create spurs that isolation
techniques (the 2024 design's isolated, gain-doubled SSPD is representative)
must suppress; and relock after disturbance is slower than a CPPLL's.

In summary, both analog and digital sampling/sub-sampling PLLs are popular
for low-jitter low-power design because the analog SSPLL achieves the best
FoM and lowest jitter, while the digital variant reduces the performance gap
with smaller area. The family's next bottleneck is not gain but robustness:
fast relock, spur isolation, and fractional-$N$ operation without giving the
gain back.

= 8. Injection-Locked PLL and Clock Multiplier
#figure(placement: bottom, image("diag_ilpll.png", width: 100%))
Injection locking theory traces to Adler [37] and Razavi [38]; frontier designs include Zhang et al. [39] and Choi and Cho [40].
The ILPLL/ILCM is a low-cost solution to achieve low-jitter performance by
simply injecting a clean reference pulse into the oscillator, simultaneously
suppressing in-band and oscillator phase noise: each injection resets the
oscillator phase before noise accumulates, which is equivalent to a very
wide effective bandwidth obtained without a wide loop. Adler's equation sets
the locking range proportional to injection strength; stronger injection
widens range and suppression but worsens reference spur and pulling. In the
corpus, injection-locked designs (76) reach median FoM −243.6 dB (n=49) and
best −262.7 dB — a 0.2-mW, 70-fs design whose authors claim −270 dB under a
normalized FoM definition, a reminder to check definitions (Sec. 15).
State-of-the-art ILPLLs achieve sub-70-fs jitter and below −250 dB FoM above
20 GHz, which makes the family attractive for mmWave LO generation where
dividers are expensive and jitter budgets are brutal.

Injection strength is the family's central knob and its central
compromise. Weak injection preserves spur and oscillator noise but locks
narrowly and suppresses little; strong injection suppresses broadly and
spurs accordingly. Sub-harmonic injection, pulse shaping, and
injection-time alignment all try to decouple suppression from spur, with
measurable success in the recent corpus. Arrays of coupled injection-locked
oscillators for mmWave beamforming are the natural extension: phase
shifting by injection control, with the PLL providing a common clean
reference. We expect ILPLL techniques to diffuse into beamformer LO
distribution even where the headline synthesizer remains a different family.

The main drawback is spur level, worse than other low-jitter PLLs because
the injection itself is a periodic disturbance. Recent spur-reduction work
— injection-time self-alignment, desensitized detectors, pulse shaping —
pushes ILCM spurs below −70 dBc, comparable with other low-spur loops. A
background PLL or frequency-tracking loop is still needed to hold the
free-running frequency inside the locking range over PVT. In summary, spur
reduction makes the ILPLL/ILCM attractive as a low-cost clock generator,
especially at mmWave; its frontier is spur and locking-range co-design, and
its natural partner is a slow, robust CPPLL or ADPLL that keeps it centered.

= 9. Multiplying DLL and Reference Oversampling
#figure(placement: top, image("diag_mdll.png", width: 100%))
Representative MDLL work includes Jhou et al. [41] and Santiccioli et al. [42].
The MDLL replaces the oscillator with a delay line whose output is
periodically replaced by a clean reference edge, so jitter accumulates over
only $N$ cycles before reset. It is a small family in the corpus (20
designs, median FoM −241.8 dB, best −254.2 dB) but a conceptually important
one: it shows that phase resetting, not feedback gain, can bound jitter, an
idea injection locking and reference oversampling both reuse. MDLL spurs
from delay-line mismatch at the reset rate, and the need for a clean
reference edge, limit its range; it remains strong for clock multiplication
in wireline and memory interfaces where the reference is already clean.

#figure(placement: bottom, image("diag_ros.png", width: 100%))
The MDLL's modern descendants are worth distinguishing from the original.
Reference-oversampling and phase-reset techniques inside digital loops use
the MDLL insight — bound the accumulation interval — without a physical
delay line, and several corpus designs labelled ADPLL or SSPLL are, in
noise terms, MDLLs with feedback. Classification by block diagram will
keep missing this; classification by noise-accumulation mechanism would
group MDLL, ILPLL, and ROS together as reset-based loops, against
gain-based loops (CPPLL, SSPLL) and quantization-based loops (ADPLL,
bang-bang). That regrouping, which the released data supports, may be the
more predictive taxonomy for the next decade.

Reference oversampling (ROS) attacks the same limit from the detector side:
compare phase several times per reference period, using multi-phase
reference edges, so the loop can run wider bandwidth at equal stability and
suppress oscillator noise further. Combined with sub-sampling detection and
DTC-based fractional operation, ROS is one of the clearest current trends in
the corpus's newest entries, and cascaded loops (next section) often use an
oversampled first stage. In summary, MDLL and ROS are less competitors to
the main families than ingredients: phase resetting and faster comparison
now appear inside SSPLLs, ILPLLs, and cascaded designs alike.

= 10. Bang-Bang PLL
#figure(placement: top, image("diag_bbpll.png", width: 100%))
Bang-bang detection in fractional-$N$ digital PLLs was demonstrated by Tasca et al. [12]; recent landmarks include Dartizio et al. [43] and Santiccioli et al. [44].
Limit-cycle behaviour sets the family's jitter floor in a way designers
can compute: the product of DCO frequency step, loop delay, and update rate
bounds the steady-state dither, and corpus designs that report these three
numbers predict their jitter well. Multi-level extensions (2-bit and 3-bit
flash detectors) buy back linearity at modest power and blur into TDC
territory; gain-calibrated bang-bang loops estimate their own describing-
function gain in background and hold bandwidth constant over jitter and
PVT. The family's efficiency advantage is largest exactly where other
detectors are weakest — highest frequency, lowest voltage — so its share
should keep rising with mmWave and near-threshold design.

The bang-bang PLL replaces the multi-bit detector with a one-bit comparator:
the loop knows only the sign of the phase error. The detector gain is
nonlinear — inversely proportional to input jitter — so the loop
self-adjusts its bandwidth, and analysis needs describing-function or
stochastic methods rather than Gardner's model. The payoff is a detector of
near-zero power and area that works at the highest frequencies and lowest
voltages, which is why BBPLLs appear in SerDes CDRs, digital sub-sampling
loops, and ultra-low-voltage designs. In the corpus the family (65 designs)
reaches median FoM −240.5 dB (n=41) and best −261.7 dB, respectable numbers
for a one-bit detector. Its costs are limit-cycle jitter set by the DCO step
and loop delay, and gain variation with jitter that complicates spur and
stability guarantees. Dithering, multi-level (flash) extensions, and
gain-calibration loops soften all three. In summary, the BBPLL is the
detector of last resort that keeps winning on efficiency; expect it wherever
power or voltage forbids a real TDC, increasingly paired with DTC fractional
cancellation.

= 11. Cascaded PLL
#figure(placement: bottom, image("diag_cascaded.png", width: 100%))
Cascaded and dual-loop examples in the corpus include Chang et al. [45] and Jung et al. [46].
Cascaded design has its own failure modes. Spur from the first stage
inside the second stage's bandwidth passes unattenuated; reference feedthrough
between stages on a shared die is a layout problem before it is a circuit
problem; and total power is the sum of two loops, so cascaded FoM only wins
when each stage is genuinely simpler than the single loop it replaces. The
corpus's successful cascaded designs share a pattern: first stage optimized
for spur and resolution, second for jitter, with the interface frequency
chosen where both are comfortable. That pattern, more than any single
circuit, is the family's contribution.

Cascading splits the synthesis problem: a first loop multiplies the reference
to a clean intermediate frequency (or performs fractional synthesis with
quantization-noise cancellation), and a second, wider-bandwidth loop cleans
up or multiplies further. Each stage strikes its own noise balance, the
second stage's reference is already low-noise, and quantization error from
the first can be cancelled in the second. The family is small (41 designs)
but strong: median FoM −243.5 dB (n=30), best −261.9 dB, and
over-represented among 2023–2026 entries, including a 2026 cascaded
sub-sampling design at 157 fs with −73 dBc spur. Cascading also matches how
systems are actually built — a crystal-referenced synthesizer feeding
per-lane SerDes PLLs is a cascaded architecture whether or not the papers
say so. The costs are area, power overhead of the first stage, and spur
management between stages. In summary, cascaded loops are the pragmatic
frontier: less a new detector than a system-level admission that one loop
cannot optimize reference noise, oscillator noise, and spur at once.

= 12. Integer-$N$ vs. Fractional-$N$: The Closing Gap
Fig. 6 plots jitter against fractional spur for the 186 designs reporting
both. Two facts stand out. First, the frontier is shared: fractional designs
now reach the same jitter as integer ones at comparable power. Second, the
cloud is sparse exactly where a system designer needs density — below
−70 dBc fractional spur at sub-100-fs jitter — because most papers report
one spur number at one channel, if any. The historical gap (fractional =
several dB worse FoM, much worse spur) has narrowed to a reporting gap. We
expect the next standard of comparison to be worst-case spur over all
channels including near-integer, stated next to jitter in the abstract;
designs that cannot state it will be assumed not to have measured it.
Fig. 7 and Fig. 8 set this gap in family context: median FoM trajectories
by era, and each family's median power–jitter operating point.

#figure(placement: top, image("fig2_jitter_spur.png", width: 100%),
  caption: [Fig. 6. Jitter vs. fractional spur (n=186 reporting both). The
  frontier is shared between integer- and fractional-$N$; the sparse corner
  is a reporting gap.])
#figure(placement: bottom, image("fig12_cat_fom_era.png", width: 100%),
  caption: [Fig. 7. Median FoM trajectory by family and era. All families
  improve; sub-sampling leads throughout; CPPLL improves slowest.])
#figure(placement: top, image("fig13_cat_power_jitter.png", width: 100%),
  caption: [Fig. 8. Median power and median jitter by family. Families
  occupy different operating points, not just different efficiencies.])

= 13. Critical Building Blocks
Oscillator noise foundations are Leeson [5], Hajimiri and Lee [6], and Razavi [47]; resonator-referenced examples include Yang et al. [29] and Bahr et al. [48].
*Oscillators.* Fig. 9 compares LC and ring designs in the corpus: median
FoM −247.9 dB (n=222) vs. −239.1 dB (n=136). The 9 dB gap is smaller than
the raw oscillator FoM gap of Sec. 2 because ring loops compensate with
bandwidth and injection — and ring share keeps rising because area, tuning
range, multi-phase outputs, and magnetic immunity matter. LC design has
moved to switched-capacitor sub-banding (keeping analog $K_"VCO"$ at
10–50 MHz/V over 15–40% total range), multi-core and transformer-coupled
tanks, class-F harmonic shaping, and series-resonance VCOs, which decouple
device swing from the supply and buy 3–6 dB of phase noise at the cost of
passive footprint and mode-ambiguity risk. Fig. 10 shows tuning range
against jitter: wide range and low jitter remain antagonistic, and designs
claiming both should be read for which one is typical-corner. Fig. 11 shows
area against process node; area does not scale with node, because inductors
and filter capacitors do not scale — a quiet argument for digital and ring
architectures in advanced CMOS.

*Calibration.* Background calibration is now a building block, not an
afterthought. LMS loops track DTC gain and INL, CP mismatch, TDC gain, and
DCO bank steps against PVT drift without interrupting lock; convergence
time and steady-state coefficient jitter trade through the step size, and
segmented calibration cuts convergence from millions of cycles to tens of
thousands. Seamless gear-shifting moves coarse banks while feedforward steps
the fine bank, avoiding phase hits during temperature excursions. The
pattern to note: calibration quality, not detector topology, increasingly
sets the spur floor, and calibration power/area is rarely included in the
headline FoM. We recommend reporting it.

Fig. 13 tracks best and median jitter by year; the median fell two orders
of magnitude while the frontier moved far less.

*Reference path.* Crystal and reference noise is the first noise source in
many low-jitter budgets, which is why PLL–crystal co-design (63.3 fs
including XO power and noise, ISSCC 2025) and reference multipliers matter:
a FoM that excludes the reference it requires is not comparable to one that
includes it.

#figure(placement: bottom, image("fig11_oscillator.png", width: 100%),
  caption: [Fig. 9. LC vs. ring oscillator designs: median FoM −247.9 vs.
  −239.1 dB. Ring share rises despite the gap.])
#figure(placement: top, image("fig14_tuning_jitter.png", width: 100%),
  caption: [Fig. 10. Tuning range vs. jitter. Wide range and low jitter
  remain antagonistic.])
#figure(placement: bottom, image("fig15_area_process.png", width: 100%),
  caption: [Fig. 11. Area vs. process node. Inductors and filter capacitors
  do not scale; neither does PLL area.])
#figure(placement: top, image("fig8_params_year.png", width: 100%),
  caption: [Fig. 12. Median power, area, process node, and output frequency
  by year. Frequency rises, node shrinks, area does not.])
#figure(placement: bottom, image("fig9_jitter_year.png", width: 100%),
  caption: [Fig. 13. Best and median jitter by year: 174 fs (2015) to
  15.8 fs (2025) at the frontier; 1,275 fs (2010) to 76 fs (2025) at the median.])

= 14. Application Pull
Application-driven examples include the cryogenic PLL of Gong et al. [49] for quantum control.
Table 3 gathers typical requirements. Wireless LO synthesis (sub-6 GHz and
mmWave) wants 30–200 fs jitter, −65 to −85 dBc spurs, 5–20 µs TDD switching,
and fine fractional resolution: fractional-$N$ SSPLL/DPLL territory. SerDes
wants 40–120 fs, integer-$N$ spectral purity, multi-phase accuracy, and
deterministic jitter below 0.5 ps peak-to-peak: SSPLL/BBPLL with LC tanks.
SoC DVFS clocking wants 0.5–3 ps, microsecond glitch-free slewing, and
supply-noise rejection: ring ADPLL, unopposed. FMCW radar wants chirp
linearity below 0.1% over gigahertz sweeps: two-point-modulated fractional
loops. IoT wants sub-milliwatt, sub-0.5-V, microsecond wake-up: the corpus's
0.4-V and sub-mW designs, often injection-locked ring loops. Cryogenic
quantum control wants 50–200 fs at 4 K inside ~10 mW: a small but growing
corpus corner where device models, not architectures, are the bottleneck.
The pattern: no family serves two rows of Table 3 best, which is why the
field keeps all nine.

#table(columns: 4, inset: 4pt,
  [*Application*], [*Typical topology*], [*Jitter*], [*Spur*],
  [5G/6G LO], [Frac-$N$ SSPLL/DPLL + LC], [30–200 fs], [−65…−85 dBc],
  [SerDes 112/224G], [SSPLL/BBPLL + LC], [40–120 fs], [−60…−75 dBc],
  [SoC DVFS], [ADPLL + ring], [0.5–3 ps], [−45…−60 dBc],
  [FMCW radar], [Two-point frac-$N$], [50–150 fs], [−60…−75 dBc],
  [IoT/BLE], [Frac ADPLL / IL ring], [0.8–3 ps], [−50…−65 dBc],
  [Quantum 4 K], [Cryo frac-$N$ + LC], [50–200 fs], [−65…−80 dBc],
)
#align(center)[#text(size: 8.5pt)[Table 3. Application requirements (orders of magnitude).]]

= 15. Reporting Audit: What the Literature Does Not Say
The FoM definition audited here follows Gao et al. [8]; survey methodology follows Wentzloff [2] and Chan et al. [3].
Fig. 14 shows reporting rates across the corpus: process 85%, power 80%,
output frequency 79%, area 60%, jitter 53%, reference spur 26%, fractional
spur 18%, jitter integration bandwidth 5%. A jitter number without its
integration band is not a specification; it is an advertisement. Bands in
the subset that states them range from 1 kHz–100 MHz to 10 kHz–30 MHz, a
spread worth several dB of FoM. Reference-noise de-embedding is stated
rarer still.

Two failure modes deserve naming. First, unit mixing: in source tables we
found rms jitter entered in picoseconds into femtosecond columns, producing
FoM values 60 dB too good (−285 dB); eleven such entries were caught by a
physical-plausibility screen (FoM below −265 dB) and verified against the
original papers. Any survey or comparison table that copies FoM without
recomputing it from power and jitter will inherit errors of exactly this
size. Second, definition mixing: normalized FoM ($"FoM"_N$, $"FoM"_T$) and
jitter–power FoM differ by 5–15 dB on the same design, and abstracts
routinely quote the better one without the subscript. Our corpus stores
them separately; readers should demand the same of comparison tables.

We propose a minimum reporting set for PLL papers: jitter with integration
band and reference source stated; worst-case fractional and reference spur
over channels including near-integer; lock/relock time; tuning range with
the corner at which jitter was measured; calibration power and area
included or explicitly excluded; FoM definition written out. None of this
costs silicon. All of it costs the option to look better than the design is. Fig. 15 and Fig. 16
show the spur frontier by year and the corpus composition by venue.

#figure(placement: top, image("fig4_reporting.png", width: 100%),
  caption: [Fig. 14. Reporting rate per parameter (1,195 designs).
  Integration bandwidth: 5%. Fractional spur: 18%.])
#figure(placement: bottom, image("fig10_spur_year.png", width: 100%),
  caption: [Fig. 15. Best reported reference and fractional spurs by year.
  Spur frontier improves slowly; reporting rate is the real limit.])
#figure(placement: top, image("fig5_venues.png", width: 100%),
  caption: [Fig. 16. Designs per venue in the corpus.])

= 16. New Structures Worth Watching
New-structure examples cited below include Gong et al. [49], Livanelioglu et al. [50], and Kumar et al. [51].
*Cascaded quantization-noise cancellation* (Sec. 11) is the clearest current
trend: cancel DSM error in a second stage rather than filtering it, and the
fractional spur problem becomes a matching problem. *PLL–crystal co-design*
moves the reference inside the FoM boundary and already holds a 63.3-fs
result including XO power. *Series-resonance and multi-core VCOs* attack
the oscillator FoM ceiling directly. *Supply-insensitive DTCs* (69 fs,
2026) remove the supply-noise term that calibration cannot track.
*Ultra-low-voltage loops* at 0.4 V and below serve energy-harvesting radios.
*Cryogenic PLLs* for quantum control are a small corpus corner with
outsized growth potential, gated by device modeling at 4 K. *Fully
synthesized DPLLs* — standard-cell loops with no custom analog — trade FoM
for design time, which for many SoCs is the right trade. Finally,
*AI-assisted calibration* is beginning to appear as learned pre-distortion
of DTC and CP nonlinearity; we expect it to merge with LMS calibration
rather than replace it, because the physics being calibrated does not care
how the coefficients were found.

= 16.1 Era-by-Era Reading of the Corpus
Table 4 splits the corpus into four eras. Three trends deserve emphasis.
First, median jitter collapsed by an order of magnitude (1,350 fs in
2003–2009 to 130 fs in 2020–2026) while median power barely moved
(17.5 mW to 12.6 mW, with a dip to 7.8 mW in 2015–2019): the field spent
its efficiency gains on jitter, not on power. Second, the best FoM of each
era is nearly constant after 2010 (−263.3, −262.7, −263.1 dB), confirming
frontier saturation; the 2003 DAC self-biased multiplier at −261.9 dB is a
useful reminder that wide-bandwidth analog loops were already excellent
before the digital turn, and that some early numbers deserve the same
integration-band skepticism as recent ones. Third, median FoM improved
21 dB across eras while best FoM improved 1 dB. Any review that plots only
records will conclude the field is stagnant; any that plots medians will
conclude it is transformed. Both are true, about different things.

#table(columns: 6, inset: 4pt,
  [*Era*], [*n*], [*Median FoM*], [*Best FoM*], [*Median jitter*], [*Median power*],
  [2003–2009], [177], [−225.7], [−261.9], [1,350 fs], [17.5 mW],
  [2010–2014], [319], [−229.4], [−263.3], [1,390 fs], [13.0 mW],
  [2015–2019], [330], [−237.1], [−262.7], [495 fs], [7.8 mW],
  [2020–2026], [325], [−247.2], [−263.1], [130 fs], [12.6 mW],
)
#align(center)[#text(size: 8.5pt)[Table 4. Era statistics (clean subset). FoM in dB.]]

Table 2 lists the frontier designs. Read it with Section 15 in mind: two
entries are delay-locked loops caught by the classifier, one is FBAR/BAW
resonator-driven rather than a pure silicon oscillator, and integration
bands differ. The table is a starting point for reading, not a podium.


= 16.2 mmWave and Terahertz Synthesis
Above 30 GHz the divider chain, not the oscillator, often sets power and
jitter: prescalers at 60 GHz burn milliwatts and add their own noise, which
is why sub-harmonic injection locking and sub-sampling — both divider-light
— hold the mmWave frontier in the corpus (60-GHz and 45-GHz entries in
Table 2). Quadrature generation adds a second problem: injection-locked
quadrature oscillators and polyphase filtering trade phase accuracy against
power, and image-rejection requirements turn I/Q phase error into a spur
budget. Toward sub-THz, multiplier chains fed by a clean 20–30 GHz PLL are
the pragmatic architecture — a cascaded loop in system clothing — and the
relevant FoM must include the multiplier chain, which papers still often
exclude.

= 16.3 Modulation: Two-Point, Chirp, and Polar
A PLL that only synthesizes CW is half a modern transmitter. Two-point
modulation injects data at both the divider (low-pass path) and the DCO
(high-pass path) so modulation bandwidth exceeds loop bandwidth; gain
matching between paths, calibrated in background, sets EVM. The same
structure generates FMCW chirps, where ramp linearity below 0.1% and
flyback time set radar range resolution and frame rate. Digital loops own
this territory because the modulation paths are arithmetic; analog loops
need DACs and matching. Corpus designs increasingly report modulation
metrics next to jitter, and we expect chirp linearity and modulation EVM to
join the minimum reporting set for synthesizer papers.

= 16.4 Lock Time, Relock, and Robustness
Lock time is reported for a minority of corpus designs, yet it decides
whether a loop can be used in TDD radios, duty-cycled IoT, and DVFS clock
trees. The pattern across families is consistent: CPPLLs lock unconditionally
and slowly; sampling and injection-locked loops lock fast within their
capture range and not at all outside it, hence auxiliary FLLs and fast-relock
schemes; ADPLLs lock in a programmed number of cycles and slew glitch-free,
which is why they own DVFS. Robustness to supply droop and substrate noise
follows a similar split — digital loops with supply-insensitive DTCs and
ring oscillators tolerate droop that detunes LC tanks. We regard relock
behavior after a stated disturbance as a first-class specification, on par
with jitter, and its absence from most abstracts as a gap the field should
close.

= 16.5 Process, Voltage, and the End of Analog Scaling
Fig. 12 shows output frequency rising and process node shrinking while area
and median power refuse to follow. Advanced nodes help digital calibration,
TDC logic, and divider speed; they hurt headroom, varactor $Q$, and
flicker noise. The corpus response is visible in family share: every
technique that moves function from analog margin to digital calibration
gains share in newer nodes, and ring oscillators — the most scalable
oscillator — gain share fastest. Ultra-low-voltage design (0.4 V class)
pushes the same logic to its limit for energy harvesting. The open question
is whether oscillator $Q$ in advanced nodes, helped by thick-metal options
and series-resonance topologies, can keep LC loops competitive at mmWave,
or whether injection-locked ring arrays take that territory too.

= 16.6 A Designer's Checklist
For readers choosing an architecture, the corpus supports a short checklist.
(1) Start from the spur budget, not the jitter budget: spur, especially
near-integer fractional spur, eliminates more families than jitter does.
(2) Price the reference: if the FoM excludes crystal power and noise, add
them back before comparing. (3) Demand worst-case numbers over channels
and corners; typical-corner jitter at a friendly channel is marketing.
(4) Budget calibration power, area, and convergence time as part of the
loop. (5) Decide the relock requirement before choosing a sampling or
injection-locked detector. (6) In advanced nodes, default to digital
assistance; analog margin is the most expensive resource on the die.
None of these steps requires new research. All of them are skipped in
print with some regularity.


= 16.7 Venue and Process Reading
Venue medians in the corpus track selectivity and scope more than quality:
ISSCC and JSSC designs cluster near the frontier because both venues select
for records; TCAS-I/II and TVLSI carry the long tail of application-specific
loops whose FoM is unremarkable and whose system value is real; ISCAS
contributes volume and most of the simulated-only entries, a reminder to
separate simulation from silicon in any comparison. Conference-to-journal
extensions (162 designs) systematically report better numbers in the journal
version — more channels measured, calibration added — so deduplication that
keeps only the conference version understates the state of the art, while
counting both overstates volume. Our venues_all field exists for exactly
this reason.

Process reading is similar. Median node shrinks across eras, but the best
FoM at each node is nearly flat: architecture and calibration, not node,
set the frontier, while node sets area, digital power, and integration
density. Ring-oscillator share rises monotonically with node shrink;
LC share holds at mmWave where tank $Q$ still pays. Supply voltage tells
the IoT story: sub-0.5-V designs are a small, fast-growing corner whose
FoM is poor and whose energy per lock is excellent — another case where
the headline metric measures the wrong thing for the application.

= 16.8 What Would Change Our Mind
Three developments would revise this paper's conclusions. First, a
detector with sub-sampling gain and PFD-class capture range at comparable
power would obsolete the auxiliary-loop compromise and probably the CPPLL
with it. Second, a resonator technology integrable at low cost — BAW/FBAR
already hints at it, with a −261 dB fractional-$N$ entry in Table 2 — would
move the reference-noise floor and re-rank families that assume a crystal.
Third, honest worst-case spur reporting, if adopted, might reveal that
several frontier families pay more for fractional operation than abstracts
suggest, and re-open the integer/fractional gap we declared closed. We
would welcome all three; the dataset is structured so each can be checked
against the corpus rather than argued from anecdotes.


= 16.9 Worked Example: Reading a FoM Claim
Consider a hypothetical abstract claiming "−262 dB FoM, 40 fs jitter,
−75 dBc fractional spur." The checklist of Section 16.6 asks: at what power
(the FoM implies 4.0 mW if jitter is 40 fs — check the paper's power
number includes calibration and reference buffer); over what integration
band (40 fs over 10 kHz–30 MHz and over 1 kHz–100 MHz are different
designs); at which channel (near-integer spur is usually 10–20 dB worse
than the reported channel); at which corner and tuning point; and with
what reference (a laboratory source at −170 dBc/Hz flatters any loop).
None of these questions accuses the authors of anything. They are the
difference between a number and a specification, and a corpus like ours —
where the same design appears in conference and journal versions with
different numbers — shows how much the answers move. Readers who apply
the checklist to Table 2 will rank its entries differently from FoM alone;
that is the point.

The same discipline applies to our own medians. A family median mixes
venues, nodes, applications, and reporting quality; it is a statement about
the literature, not about the topology's ceiling. We report medians because
diffusion is the story of the last decade, and frontier points because
ceilings matter for the next one, and we have tried never to let one
masquerade as the other.


= 16.10 Outlook by Application
Wireless: expect fractional-$N$ sub-sampling and cascaded loops to absorb
mmWave LO synthesis, with spur-over-channels as the gating specification.
Wireline: integer-$N$ SSPLL/BBPLL with multi-phase LC tanks, jitter budgets
tightening with PAM4 baud rate. Computing: ring ADPLLs everywhere, fully
synthesized where design time dominates. Radar: two-point modulation
linearity and chirp agility. IoT: sub-0.5-V injection-locked and MDLL-style
reset loops, energy per lock as the metric. Quantum: cryogenic loops whose
bottleneck is device modeling. Across all six, calibration quality and
reporting honesty — not a new detector — are the most valuable
improvements available today.

= 16.11 Limitations of This Survey
Four limitations should be kept in mind. First, coverage: the corpus is a
collection, not a census; venues and years are unevenly represented, and
industry designs that never reach ISSCC or JSSC are invisible. Second,
abstract-level entries for 2023–2026 lack full-text metrics, so recent-era
medians are biased toward headline numbers. Third, keyword classification
misassigns hybrid designs at the few-percent level (Appendix B). Fourth,
jitter integration bands are missing for 95% of entries, so every FoM
comparison in this paper inherits that uncertainty; we have treated FoM as
a diffusion metric, where band differences average out, rather than a
ranking metric, where they do not. A reader who needs a ranking for a
specific application should filter the dataset to designs reporting bands,
spurs, and corners, accept the smaller sample, and compare within it. The
dataset is built to make that filtering easy, and to make its cost in
sample size visible.

= 17. Conclusions
In summary, the charge-pump PLL lost the FoM race and kept the robustness
race; fractional-$N$ synthesis with DTC cancellation closed the
integer/fractional gap and made calibration the spur bottleneck; the ADPLL
won volume, portability, and SoC clocking while paying a TDC-efficiency tax
at the frontier; sub-sampling loops hold the best median and frontier FoM
and are spending it on robustness; injection locking is the low-cost mmWave
answer whose spur problem is nearly solved; bang-bang detectors win wherever
power or voltage forbids a TDC; cascaded loops admit, usefully, that one
loop cannot optimize everything. The frontier FoM has saturated near
−263 dB, so the next decade's gains will show up as diffusion — median FoM,
spur honesty, relock robustness, cryogenic and sub-0.5-V operation — rather
than as new records. The dataset behind this paper is public and updated
weekly; we invite corrections, additions, and the reporting discipline of
Section 15. Hope you find this paper useful for your future research and
work.

*Acknowledgments* — This survey builds on the ETH-EECIS PLL Survey by
Parham Davami and Taekwang Jang (MIT License), whose data subset is included
with attribution, and follows the database-first methodology of the
Michigan WICS Ultra-Low-Power Radio Survey. Writing style follows the
trending-directions review format of Chan et al., J. Semicond. 2022.

*References*
[1] P. Davami and T. Jang, "Phase-Locked Loops (PLL) Performance Survey," ETH-EECIS, 2025. github.com/ETH-EECIS/PLL-Survey (MIT License; data subset included with attribution)
[2] D. D. Wentzloff, "Ultra-Low Power Radio Survey," Univ. of Michigan WICS, online. eecs.umich.edu/wics/low_power_radio_survey.html
[3] C.-H. Chan et al., "Trending IC design directions in 2022," J. Semicond. 43, 071401 (2022). doi:10.1088/1674-4926/43/7/071401
[4] F. M. Gardner, "Charge-pump phase-lock loops," IEEE Trans. Commun. 28(11), 1849–1858 (1980). doi:10.1109/TCOM.1980.1094619
[5] D. B. Leeson, "A simple model of feedback oscillator noise spectrum," Proc. IEEE 54(2), 329–330 (1966). doi:10.1109/PROC.1966.4682
[6] A. Hajimiri and T. H. Lee, "A general theory of phase noise in electrical oscillators," IEEE J. Solid-State Circuits 33(2), 179–194 (1998). doi:10.1109/4.658619
[7] R. B. Staszewski et al., "All-digital PLL and transmitter for mobile phones," IEEE J. Solid-State Circuits 40(12), 2469–2482 (2005). doi:10.1109/JSSC.2005.857417
[8] X. Gao, E. A. M. Klumperink, P. F. J. Geraedts, and B. Nauta, "Jitter analysis and a benchmarking figure-of-merit for phase-locked loops," IEEE Trans. Circuits Syst. II 56(2), 117–121 (2009). doi:10.1109/TCSII.2008.2010189
[9] X. Gao, E. A. M. Klumperink, M. Bohsali, and B. Nauta, "A low noise sub-sampling PLL in which divider noise is eliminated and PD/CP noise is not multiplied by N²," IEEE J. Solid-State Circuits 44(12), 3253–3263 (2009). doi:10.1109/JSSC.2009.2032723
[10] M. H. Perrott, T. L. Tewksbury, and C. G. Sodini, "A 27-mW CMOS fractional-N synthesizer using digital compensation for 2.5-Mb/s GFSK modulation," IEEE J. Solid-State Circuits 32(12), 2048–2060 (1997). doi:10.1109/4.643663
[11] M. H. Perrott, M. D. Trott, and C. G. Sodini, "A modeling approach for Σ-Δ fractional-N frequency synthesizers allowing straightforward noise analysis," IEEE J. Solid-State Circuits 37(8), 1028–1038 (2002). doi:10.1109/JSSC.2002.800925
[12] D. Tasca et al., "A 2.9–4.0-GHz fractional-N digital PLL with bang-bang phase detector and 560 fs rms jitter at 4.5 mW power," IEEE J. Solid-State Circuits 46(12), 2745–2758 (2011). doi:10.1109/JSSC.2011.2162917
[13] F. M. Gardner, Phaselock Techniques, 3rd ed. Wiley, 2005.
[14] R. E. Best, Phase-Locked Loops: Design, Simulation, and Applications, 6th ed. McGraw-Hill, 2007.
[15] R. B. Staszewski and P. T. Balsara, All-Digital Frequency Synthesizer in Deep-Submicron CMOS. Wiley, 2006.
[16] B. Razavi, Design of CMOS Phase-Locked Loops: From Circuit Level to Architecture Level. Cambridge Univ. Press, 2020.
[17] W. R. Bennett, "Spectra of quantized signals," Bell Syst. Tech. J. 27(3), 446–472 (1948).
[18] S. R. Norsworthy, R. Schreier, and G. C. Temes, Eds., Delta-Sigma Data Converters: Theory, Design, and Simulation. IEEE Press, 1997.
[19] A. A. Abidi, "Phase noise and jitter in CMOS ring oscillators," IEEE J. Solid-State Circuits 41(8), 1803–1816 (2006).
[20] D. A. Johns and K. Martin, Analog Integrated Circuit Design, 2nd ed. Wiley, 2008.
[21] J. A. Crawford, Frequency Synthesizer Design Handbook. Artech House, 1994.
[22] T. H. Lee, The Design of CMOS Radio-Frequency Integrated Circuits, 2nd ed. Cambridge Univ. Press, 2004.
[23] J. Craninckx and M. S. J. Steyaert, "A 1.8-GHz low-phase-noise CMOS VCO using optimized hollow spiral inductors," IEEE J. Solid-State Circuits 32(5), 736–744 (1997).
[24] A. Hajimiri and T. H. Lee, "Design issues in CMOS differential LC oscillators," IEEE J. Solid-State Circuits 34(5), 717–724 (1999).
[25] P. Andreani, X. Wang, L. Vandi, and A. Fard, "A study of phase noise in Colpitts and LC-tank CMOS oscillators," IEEE J. Solid-State Circuits 40(5), 1107–1118 (2005).
[26] E. Hegazi, H. Sjöland, and A. A. Abidi, "A filtering technique to lower LC oscillator phase noise," IEEE J. Solid-State Circuits 36(12), 1921–1930 (2001).
[27] Z. Ye, X. Geng, Y. Xiao, Q. Xie, and Z. Wang, "A Sub-50-fsrms Jitter Fractional-N CPPLL Based on a Dual-DTC-Assisted Time-Amplifying Phase-Frequency Detector With Cascadable DTC Nonlinearity Compensation Algorithm," IEEE J. Solid-State Circuits, 2024. (corpus entry, see [52])
[28] J. G. Maneatis, "Self-biased high-bandwidth low-jitter 1-to-4096 multiplier clock generator PLL," Proc. DAC, 2003. (corpus entry)
[29] D. Yang, D. Murphy, and H. Darabi, "An FBAR Driven −261dB FOM Fractional-N PLL," IEEE RFIC Symp., 2021. (corpus entry)
[30] D.-S. Kim and D.-K. Jeong, "A 1.35GHz all-digital fractional-N PLL with adaptive loop gain controller and fractional divider," IEEE A-SSCC, 2009. (corpus entry)
[31] S. Gallucci et al., "A Low-Noise Digital PLL With an Adaptive Common-Mode Resonance Tuning Technique for Voltage-Biased Oscillators," IEEE J. Solid-State Circuits, 2025. (corpus entry)
[32] T. Siriburanon et al., "A 60-GHz sub-sampling frequency synthesizer using sub-harmonic injection-locked quadrature oscillators," IEEE RFIC Symp., 2014. (corpus entry)
[33] S. Lee, "A −40-dBc Integrated-Phase-Noise 45-GHz Sub-Sampling PLL with 3.9-dBm Output and 2.1% DC-to-RF Efficiency," IEEE RFIC Symp., 2019. (corpus entry)
[34] Y. Xu et al., "A 13.75-14.75-GHz 32.1-fsRMS Jitter -100.6-dBc Reference Spur -261.4-dB FoM Sub-Sampling PLL Using a KPD-Doubled Isolated Sub-Sampling Phase Detector for Reliable Spur-Jitter-Joint Optimization," IEEE A-SSCC, 2024. (corpus entry)
[35] Y. Zhao and B. Razavi, "A 19-GHz PLL with 20.3-fs Jitter," IEEE VLSI Symp., 2021. (corpus entry)
[36] Y. Zhao, M. Forghani, and B. Razavi, "A 20-GHz PLL With 20.9-fs Random Jitter," IEEE J. Solid-State Circuits, 2023. (corpus entry)
[37] R. Adler, "A study of locking phenomena in oscillators," Proc. IRE 34(6), 351–357 (1946).
[38] B. Razavi, "A study of injection locking and pulling in oscillators," IEEE J. Solid-State Circuits 39(9), 1415–1424 (2004).
[39] H. Zhang et al., "0.2mW 70fsrms-Jitter Injection-Locked PLL Using De-Sensitized SSPD-Based Injecting-Time Self-Alignment Achieving -270dB FoM and -66dBc Reference Spur," IEEE VLSI Symp., 2019. (corpus entry)
[40] H. Choi and S. Cho, "A 7.5-GHz Subharmonic Injection-Locked Clock Multiplier Featuring a 120× Multiplying Factor and 92.3-fs RMS Jitter Including Reference Spur," IEEE J. Solid-State Circuits, 2024. (corpus entry)
[41] D.-E. Jhou, W.-S. Chang, and T.-C. Lee, "A 5.12-GHz fractional-N frequency synthesizer with an LC-VCO-based MDLL," IEEE VLSI Symp., 2017. (corpus entry)
[42] A. Santiccioli et al., "A 1.6-to-3.0-GHz Fractional-N MDLL With a Digital-to-Time Converter Range-Reduction Technique Achieving 397-fs Jitter at 2.5-mW Power," IEEE J. Solid-State Circuits, 2019. (corpus entry)
[43] S. M. Dartizio et al., "A 12.9-to-15.1-GHz Digital PLL Based on a Bang-Bang Phase Detector With Adaptively Optimized Noise Shaping," IEEE J. Solid-State Circuits, 2022. (corpus entry)
[44] A. Santiccioli et al., "A 66fsrms Jitter 12.8-to-15.2GHz Fractional-N Bang-Bang PLL with Digital Frequency-Error Recovery for Fast Locking," IEEE ISSCC, 2020. (corpus entry)
[45] J. Chang et al., "A 0.7-V 26.2-28.5 GHz Dual-Loop Double-Sampling PLL with Floating Capacitor OTA Based Gm-CP Achieving a 45.4-fsRMS Jitter," IEEE CICC, 2025. (corpus entry)
[46] J. Jung et al., "A 60-GHz Low-Noise mmWave Divider-Less Fractional-N Cascaded PLL Achieving −250.2-dB FoMJ in 28-nm CMOS," IEEE J. Solid-State Circuits, 2026. (corpus entry)
[47] B. Razavi, "A study of phase noise in CMOS oscillators," IEEE J. Solid-State Circuits 31(3), 331–343 (1996).
[48] B. Bahr et al., "Near-Field-Coupled Bondless BAW Oscillators in WCSP Package with 46fs Jitter," IEEE RFIC Symp., 2021. (corpus entry)
[49] J. Gong, E. Charbon, F. Sebastiano, and M. Babaie, "A 2.7mW 45fsrms-Jitter Cryogenic Dynamic-Amplifier-Based PLL for Quantum Computing Applications," IEEE CICC, 2021. (corpus entry)
[50] C. Livanelioglu et al., "A 4.6-GHz 54.5-fsrms PLL-XO Co-Design Featuring a Pulse-Injection XO Driver," IEEE J. Solid-State Circuits, 2025. (corpus entry)
[51] S. Kumar et al., "A Ping-Pong Charge-Sharing Locking PLL With Implicit Reference Doubling and Simultaneous Frequency/Duty-Cycle Calibrations," IEEE J. Solid-State Circuits, 2025. (corpus entry)
[52] ai4icer, "Phase-Locked Loop Survey dataset (1,195 PLL designs, 2003–2026)," 2026. github.com/ai4icer/phase-locked-loop-survey — full per-design provenance, source URLs, and the complete 1,195-entry reference list; every design plotted or tabulated in this paper is a row of this dataset.

= Appendix A. Dataset Schema
Each design is one row with the following fields: title, authors,
institution, venue, venues_all, year, topic (PLL/VCO), architecture and
technique text, process node, supply voltage, output and reference
frequency, division ratio, tuning range, power, area, rms jitter, jitter
integration band, phase noise at stated offsets, reference spur, fractional
spur, lock time, simulated flag, quality flags, recomputed $"FoM"_"JP"$,
legacy FoM as reported, source provenance, and source URL where applicable.
The schema follows three rules. Raw values are never overwritten:
corrections (for example the picosecond/femtosecond unit repair of
Section 15) are applied in derived fields with a quality flag naming the
rule. Missing is NR, never zero and never interpolated. Every derived
number can be traced to raw fields by a released script, so a reader who
disagrees with our FoM definition can recompute the corpus under theirs in
minutes. VCO-only entries (90) share the schema with topic=VCO and are
excluded from PLL statistics; they are retained because oscillator trends
(Sec. 13) need them.

= Appendix B. Classification Rules and Known Errors
Family assignment is keyword-based over title and technique fields, most
specific first: cascaded, sub-sampling, injection-locked, MDLL, bang-bang,
ADPLL/DPLL, CPPLL/analog, fractional-$N$ (other), other/integer-$N$. Known
error modes: delay-locked loops with PLL-like titles enter cascaded or
bang-bang (two frontier entries in Table 2); resonator-referenced designs
(FBAR/BAW) classify by loop topology although their reference is not
silicon; hybrid analog/digital loops classify by whichever keyword appears
first in priority order. We estimate family counts are accurate to a few
percent and medians to well under a decibel, but individual assignments
should be checked before citing a single design's family. The classifier is
released so corrections can be proposed as pull requests against explicit
rules rather than against our judgment.

= Appendix C. Reproducibility
The public repository contains the unified CSV and SQLite database, the
enrichment list with source URLs, figure and diagram scripts, this paper's
Typst source, and the ETH-EECIS subset with its license. Rebuilding the
corpus runs three scripts in order (unify, append enrichment, merge
ETH-EECIS); figures regenerate from the CSV alone. A weekly job searches
for new PLL publications, appends verifiable entries with provenance, syncs
the ETH-EECIS data (text only; no third-party code is executed), rebuilds,
and reports the delta. Numbers in this paper are a snapshot of the corpus
at submission; the repository is the living version, and where the two
disagree the repository is newer.

*Band-labelled subset check.* Restricting to the 62 entries (10.4% of
those reporting power and jitter) whose integration band is recorded
leaves the picture unchanged: median FoM −240.6 dB vs. −240.5 dB for
unlabelled entries, and a best FoM of −263.1 dB (10 kHz–100 MHz) vs.
−263.3 dB overall. The frontier is therefore not an artefact of
unlabelled integration bands, although the labelled subset is venue-
and era-skewed (21/62 VLSI; 2/62 from 2023+) and cannot support trend
claims of its own.

= Appendix D. Historical Note: Before the Corpus
The corpus starts in 2003, but the CPPLL era it inherits began earlier:
Gardner's charge-pump analysis (1980), the dual-modulus prescaler and
fractional-$N$ synthesizers of the 1980s–1990s cellular build-out, and the
delta-sigma fractional-$N$ work that made GSM-class channel resolution
compatible with low phase noise. Two lessons from that era still hold.
First, every architecture transition was forced by a system specification
(channel spacing, EVM, data rate, energy per bit), never by FoM alone;
readers forecasting the next transition should watch specifications, not
records. Second, the winning topology was rarely the best-performing one
in its first papers: fractional-$N$, ADPLL, and sub-sampling loops all
spent years as curiosities with worse numbers than the incumbent before
calibration and process scaling closed the gap. The current curiosities —
cryogenic loops, fully synthesized DPLLs, learned calibration — deserve
the same patience.



