// IEEE Journal of Solid-State Circuits (JSSC) / IEEE Transactions Style
// Tutorial-Review Paper — Silicon Phase-Locked Loops, 2003–2026

#set document(
  title: "From Charge-Pump Loops to Femtosecond Synthesis: Architectures, Circuit Mechanisms, and Quantitative Benchmarking of Silicon Phase-Locked Loops, 2003–2026",
  author: "ai4icer",
)

#set page(
  paper: "us-letter",
  columns: 2,
  margin: (x: 0.60in, top: 0.68in, bottom: 0.64in),
  header: context {
    let pg = counter(page).get().first()
    if pg == 1 {
      align(center)[
        #text(size: 7.2pt, tracking: 0.04em, fill: rgb("#444444"))[
          IEEE JSSC / TRANSACTIONS-STYLE TUTORIAL-REVIEW PREPRINT #sym.dot.c DECEMBER 2026 #sym.dot.c NOT PEER REVIEWED
        ]
      ]
      v(-4pt)
      line(length: 100%, stroke: 0.45pt + rgb("#888888"))
    } else {
      grid(
        columns: (1fr, auto),
        align(left)[#text(size: 7.2pt, fill: rgb("#444444"))[#smallcaps[Silicon Phase-Locked Loop Architectures, Circuit Mechanisms, and Benchmarking (2003–2026)]]],
        align(right)[#text(size: 7.5pt)[#pg]],
      )
      v(-4pt)
      line(length: 100%, stroke: 0.4pt + rgb("#888888"))
    }
  },
  footer: context {
    let pg = counter(page).get().first()
    if pg == 1 {
      line(length: 100%, stroke: 0.35pt + rgb("#AAAAAA"))
      v(-3pt)
      align(left)[#text(size: 6.8pt, fill: rgb("#444444"))[
        Dataset & reproducible code: github.com/ai4icer/phase-locked-loop-survey (Code: MIT; Data: CC-BY 4.0; ETH-EECIS subset: MIT).
      ]]
    }
  },
)

#set columns(gutter: 0.19in)
#set text(font: ("Nimbus Roman", "Liberation Serif"), size: 9.2pt, lang: "en")
#set par(justify: true, leading: 0.49em, first-line-indent: 1em, spacing: 0.47em)
#set math.equation(numbering: "(1)")
#show math.equation: set text(size: 8.6pt)
#set place(clearance: 8pt)
#set figure(gap: 4pt)
#show figure.caption: it => block(width: 100%)[
  #text(size: 7.6pt, fill: rgb("#1A1A1A"))[#it.body]
]
#show figure.where(kind: table): set figure.caption(position: top)
#set table(
  stroke: (x, y) => if y == 0 { (top: 0.9pt + black, bottom: 0.45pt + black) } else if y == 1 { none } else { none },
  inset: (x: 4pt, y: 3pt),
)

// IEEE Heading Styles
#show heading.where(level: 1): it => block(above: 0.92em, below: 0.44em, width: 100%, sticky: true)[
  #align(center)[#text(size: 9.4pt, weight: "regular")[#smallcaps(it.body)]]
]
#show heading.where(level: 2): it => block(above: 0.68em, below: 0.28em, sticky: true)[
  #text(size: 9.1pt, style: "italic")[#it.body]
]
#show heading.where(level: 3): it => block(above: 0.5em, below: 0.2em, sticky: true)[
  #h(0.8em)#text(size: 9.0pt, style: "italic")[#it.body]
]

#let tbl-cap(num, title) = [
  #align(center)[
    #text(size: 7.8pt)[TABLE #num]\
    #text(size: 7.6pt)[#smallcaps[#title]]
  ]
]

#let dropcap(letter, rest) = [
  #par(first-line-indent: 0pt)[
    #box(width: 1.65em, height: 1.78em, baseline: 0.42em)[
      #align(center + top)[#text(size: 23pt, weight: "bold")[#letter]]
    ]#h(-0.08em)#smallcaps[#rest]
  ]
]

// =========================================================================
// IEEE TITLE BANNER (Full Width)
// =========================================================================
#place(top, scope: "parent", float: true)[
  #align(center)[
    #text(size: 18.5pt, weight: "regular", hyphenate: false)[
      From Charge-Pump Loops to Femtosecond Synthesis:\
      Architectures, Circuit Mechanisms, and Quantitative\
      Benchmarking of Silicon Phase-Locked Loops, 2003–2026
    ]
    #v(0.75em)
    #text(size: 10.2pt)[ai4icer]
    #v(0.25em)
    #text(size: 8.2pt, style: "italic", fill: rgb("#333333"))[
      Tutorial-Review Preprint #sym.dot.c Unified Corpus of 1,195 Published Silicon PLLs Across 13 IEEE Venues
    ]
    #v(0.55em)
  ]
]

#block[
  #text(size: 8.4pt)[
    #par(first-line-indent: 0pt)[
      *Abstract*—Silicon phase-locked loops (PLLs) govern the error-vector magnitude (EVM) of 5G/6G radios, the bit-error rate of 112/224-Gb/s PAM4 SerDes links, the range resolution of FMCW automotive radars, and the phase fidelity of cryogenic quantum controllers. Over the past two decades, PLL design evolved from narrow-bandwidth charge-pump synthesizers limited by $N^2$-multiplied detector noise into hybrid analog–digital sampling, bang-bang, injection-locked, and cascaded loops delivering sub-20-fs integrated jitter. This tutorial-review unifies theoretical phase-domain analysis, transistor-level circuit trade-offs, and quantitative benchmarking anchored to a curated database of *1,195 published silicon PLLs* (1,151 clean entries, 90 standalone VCO references) spanning 13 venues from 2003 to 2026, with ETH-EECIS metadata losslessly integrated and every jitter–power figure of merit ($upright("FoM")_(upright("JP"))$) recomputed uniformly. Across all families, a three-axis physical taxonomy separates (I) slope- and gain-enhanced feedback loops (CPPLL, SSPLL/D-SSPLL), (II) time-quantized digital loops (TDC-ADPLL, 1-bit BB-DPLL), and (III) periodic phase-reset, quantization-noise-canceling, and multi-loop topologies (ILPLL/ILCM, MDLL, fractional-$N$ DTC-QNC, cascaded). Empirical stratification reveals that while the best reported $upright("FoM")_(upright("JP"))$ saturated near $-263" dB"$ after 2014, the corpus median improved by $23" dB"$ ($-227" dB"$ in 2010 to $-250" dB"$ in 2025–2026), driven by a tenfold collapse in median jitter ($1,350 arrow.r 130" fs"$) at nearly unchanged power ($17.5 arrow.r 12.6" mW"$). Process-node analysis locates a median FoM sweet spot at 28–45 nm ($-245.4" dB"$), carrier-band analysis peaks at 10–25 GHz ($-247.6" dB"$), and fractional-$N$ DTC cancellation narrows the historical integer-versus-fractional FoM penalty to $1.6" dB"$ in 2020–2026. Finally, a reporting audit exposes critical blind spots—only $5.4%$ of designs state jitter integration bandwidth, $17.9%$ fractional spurs, and $25.5%$ reference spurs—and proposes a six-point minimum reporting protocol alongside application-driven architecture selection rules.
    ]
    #v(0.3em)
    #par(first-line-indent: 0pt)[
      *Index Terms*—All-digital PLL (ADPLL), bang-bang PLL (BBPLL), cascaded PLL, charge-pump PLL (CPPLL), digital-to-time converter (DTC), figure of merit ($upright("FoM")_(upright("JP"))$), fractional-$N$, injection-locked clock multiplier (ILCM), jitter, phase noise, multiplying DLL (MDLL), spur, sub-sampling PLL (SSPLL).
    ]
  ]
]

// =========================================================================
// SECTION I: INTRODUCTION
// =========================================================================
= I. Introduction

#dropcap("P", "hase-locked loops") sit at the timing bottleneck of almost every modern electronic system. In a 256-QAM sub-6-GHz or millimeter-wave (mmWave) transceiver, integrated local-oscillator (LO) rms jitter must fall below tens of femtoseconds before reciprocal mixing and phase noise collapse error-vector magnitude (EVM). In a 112- or 224-Gb/s PAM4 wireline link, sampling-clock random jitter budgets tighten toward 50–100 fs alongside strict deterministic-jitter and multiphase-accuracy constraints. Automotive 77-GHz FMCW radars demand sub-$0.1%$ chirp linearity across multi-gigahertz ramps to prevent ghost targets, whereas battery-powered IoT nodes prioritize sub-milliwatt power and microsecond wake-up. At the frontier of computing, cryogenic CMOS controllers for superconducting and spin qubits require $<200" fs"$ clocks operating at 4 K within a milliwatt thermal envelope [49].

No single classical phase-locked topology satisfies all of these axes simultaneously. Consequently, the solid-state circuits community introduced, hybridized, and refined nine recognizable architecture families over the last two decades. Tracking these shifts requires more than anecdotal record tables: because conference-to-journal extensions, unit-mixing slips, and non-uniform figure-of-merit (FoM) definitions routinely distort single-paper comparisons, a rigorous review must tie *circuit physics* directly to a *uniformly audited empirical corpus*.

The central empirical thesis of this paper is **frontier saturation versus median diffusion**. While the best reported jitter–power FoM has hovered between $-258$ and $-263.3" dB"$ since 2014, the corpus *median* improved steadily by roughly $23" dB"$ from 2010 ($-227" dB"$) to 2025–2026 ($-250" dB"$). Progress over the past decade therefore reflects architectural *diffusion*—techniques that once defined isolated ISSCC records (sub-sampling detection, background DTC calibration, harmonic-shaped LC tanks) have become baseline engineering practice.

This paper makes four archival contributions:
1. *Unified Theory & Physical Taxonomy* (Sections II–III): Derives detector-gain, quantization-floor, spur-folding, and Adler reset bounds across nine PLL families, organized into a three-axis physical taxonomy.
2. *Transistor- and Block-Level Circuit Analysis* (Sections IV–VIII): Contrasts the dominant sensing, linearization, phase-reset, and resonator mechanisms using CAD-grade vector schematics highlighting exact noise- and spur-limiting nodes.
3. *Stratified Quantitative Benchmarking* (Section IX): Cross-tabulates 1,195 designs (1,151 clean) by architecture family, integer-$N$ vs. fractional-$N$ mode, LC vs. ring oscillator, CMOS process node ($gt.eq 130" nm"$ to $lt.eq 7" nm"$), carrier-frequency band ($<3" GHz"$ to $gt.eq 60" GHz"$), and publication era (2003–2026).
4. *Reporting Audit & Selection Protocol* (Section X): Quantifies missing-parameter blind spots, documents a $60" dB"$ ps/fs unit-mixing failure mode, validates the band-labeled subset, and establishes a six-point minimum reporting standard.

// =========================================================================
// SECTION II: UNIFIED LOOP, NOISE, SPUR, AND FoM THEORY
// =========================================================================
= II. Unified Loop, Noise, Spur, and FoM Theory

#figure(
  placement: top,
  scope: "parent",
  image("fig_taxonomy_noise.svg", width: 100%),
  caption: [Fig. 1. Unified analytical framework and taxonomy. (a) Linearized $s$-domain phase-noise and spur model highlighting additive detector, DTC nonlinearity, oscillator, and $Sigma Delta$ quantization error sources. (b) Closed-loop phase-noise spectrum $cal(L)(Delta f)$ comparing narrow-bandwidth PFD-CPPLL ($N^2$-elevated in-band floor) against wide-bandwidth $N^2$-free sub-sampling loop, illustrating the integrated jitter reduction $Delta sigma_(upright("rms"))^2$. (c) Three-axis physical taxonomy grouping all 1,195 silicon PLLs by dominant noise-suppression mechanism (median $upright("FoM")_(upright("JP"))$ reported over the clean subset).],
)

== A. Linear Phase-Domain Model and Optimal Loop Bandwidth

Under small-phase-error locking and loop bandwidth $omega_(upright("BW")) lt.double 2pi f_(upright("REF"))$, the continuous-time model of Fig. 1(a) governs output phase fluctuations $phi_(upright("out"))(s)$ [4], [13], [16]. Defining open-loop gain $L(s) = K_(upright("PD")) F(s) K_(upright("VCO")) / (N s)$, where $K_(upright("PD"))$ is the effective phase-detector gain, $F(s)$ is the loop filter transfer function, $K_(upright("VCO"))$ is oscillator tuning sensitivity (rad/s/V), and $N$ is the mean feedback division ratio, the closed-loop low-pass and high-pass transfer functions are
$ H_(upright("LP"))(s) = frac(L(s), 1 + L(s)),  quad quad  H_(upright("HP"))(s) = frac(1, 1 + L(s)). $

Referring reference phase noise $phi_(upright("ref"))$, detector/charge-pump noise $phi_(upright("PD"))$, DTC nonlinearity error $phi_(upright("DTC,INL"))$, divider/$Sigma Delta$ quantization error $phi_(Delta Sigma)$, and free-running oscillator noise $phi_(upright("VCO"))$ to the output gives
$ phi_(upright("out"))(s) = & N H_(upright("LP"))(s) (phi_(upright("ref")) + frac(phi_(upright("PD")), K_(upright("PD"))) + phi_(upright("DTC,INL")) + phi_(Delta Sigma)) \
  & + H_(upright("HP"))(s) phi_(upright("VCO")). $

Because $H_(upright("LP"))(s)$ tracks in-band noise while $H_(upright("HP"))(s)$ suppresses low-offset oscillator noise, the integrated rms jitter $sigma_(upright("rms"))$ satisfies
$ sigma_(upright("rms")) = frac(1, 2 pi f_(upright("out"))) sqrt(2 integral_(f_1)^(f_2) 10^(cal(L)_(upright("out"))(Delta f) / 10) dif (Delta f)) $
and achieves a global minimum when $omega_(upright("BW"))$ sits at the intersection of the in-band flat noise floor and the oscillator's $-20" dB/dec"$ (or $-30" dB/dec"$ flicker) skirt [8]. As illustrated in Fig. 1(b), *every PLL architecture innovation over the past 23 years modifies one of three terms in (2)*: (i) raising $K_(upright("PD"))$ or removing the $N$ factor multiplying $phi_(upright("PD"))$, (ii) cancelling $phi_(Delta Sigma)$ before detection, or (iii) periodically resetting $phi_(upright("VCO"))$ in the time domain to enforce a wider effective high-pass corner.

== B. Detector Gain Physics Across Sensing Modalities

The input-referred phase noise $cal(S)_(phi,upright("PD,in")) = cal(S)_(upright("det")) / K_(upright("PD"))^2$ reveals why detector physics dominates power–jitter efficiency:

1) *Tri-State PFD–Charge Pump (CPPLL)*: In Gardner's averaged model [4], a PFD comparing divided edges against $f_(upright("REF"))$ drives switched current sources $I_(upright("CP"))$, yielding
$ K_(upright("PD,CP")) = frac(I_(upright("CP")), 2 pi) quad "(A/rad)", quad cal(L)_(upright("in,CP")) prop frac(4 k T gamma g_(m,upright("CP")) (tau_(upright("rst")) / T_(upright("REF"))), (I_(upright("CP")) / (2 pi))^2) N^2. $
Lowering in-band noise forces higher $I_(upright("CP"))$, wider reset-free switches, and proportionally larger loop-filter capacitors to hold $omega_(upright("BW"))$ fixed, while the factor $N^2$ imposes a $20 log_(10) N$ penalty (e.g., $34" dB"$ at $N = 50$).

2) *Sub-Sampling Phase Detector (SSPD)*: By sampling the VCO sinusoid $A_(upright("VCO"))sin(omega_(upright("VCO")) t)$ directly at $f_(upright("REF"))$ with zero divider in the phase path [9], the sampler exhibits slew-rate gain
$ K_(upright("SSPD")) = A_(upright("VCO")) omega_(upright("VCO")) frac(tau_p, T_(upright("REF"))) G_m, quad "gain ratio" prop frac(A_(upright("VCO")) omega_(upright("VCO")), I_(upright("CP")) / (2 pi N)). $
Eliminating the $N^2$ multiplication immediately yields $20 log_(10) N$ noise suppression at equal detector power, explaining the wide $omega_(upright("BW,SS"))$ shift in Fig. 1(b).

3) *Multi-Bit TDC (ADPLL)*: Quantizing phase error in uniform steps $Delta t_(upright("TDC"))$ produces white quantization noise (assuming busy excitation) with single-sided in-band PSD [7], [15]
$ cal(L)_(upright("TDC")) = frac((2 pi)^2, 12) (frac(Delta t_(upright("TDC")), T_(upright("VCO"))))^2 frac(1, f_(upright("REF"))). $
Reaching $-110" dBc/Hz"$ at $f_(upright("out")) = 10" GHz"$ and $f_(upright("REF")) = 100" MHz"$ requires $Delta t_(upright("TDC")) < 1" ps"$, imposing a severe resolution-per-milliwatt wall on Vernier and flash TDCs.

4) *1-Bit Bang-Bang PD (BBPD)*: A DFF or sense-amplifier slicer evaluates $upright("sign")(Delta t)$. For Gaussian total input time error with rms $sigma_(Delta t)$ (dominated by random jitter once fractional quantization error is removed by a DTC), Bussgang linearization gives effective gain [12]
$ K_(upright("BB")) = sqrt(frac(2, pi)) frac(1, sigma_(Delta t)), quad sigma_(upright("LC")) prop K_(upright("DCO")) T_(upright("REF")) (D_(upright("delay")) + 1). $
Because $K_(upright("BB"))$ varies inversely with $sigma_(Delta t)$, loop bandwidth self-modulates with jitter and PVT, necessitating background gain tracking and bounding minimum jitter by the digital limit-cycle product $sigma_(upright("LC"))$.

== C. Periodic Phase Reset and Adler Injection Dynamics

Injection-locked multipliers (ILCM/ILPLL) and multiplying DLLs (MDLL) bypass feedback loop-bandwidth limits by resetting oscillator phase every $T_(upright("REF"))$ directly in the time domain. Under narrow-pulse or weak sinusoidal injection of current amplitude $I_(upright("inj"))$ into an LC tank with loaded quality factor $Q_L$ and oscillation current $I_(upright("osc"))$, Adler's equation bounds the single-sided locking range $Delta omega_L$ [37], [38]:
$ frac(Delta omega_L, omega_0) approx frac(1, 2 Q_L) frac(I_(upright("inj")), I_(upright("osc"))) frac(1, sqrt(1 - (I_(upright("inj")) / I_(upright("osc")))^2)) approx frac(1, 2 Q_L) frac(I_(upright("inj")), I_(upright("osc"))). $
Stronger injection widens $Delta omega_L$ and raises the effective noise-filtering corner, but injects a stronger periodic phase perturbation—directly trading phase-noise suppression against reference spur.

== D. Spur Folding, Oscillator Physics, and Unified FoM Definitions

Periodic control-voltage ripple $Delta V_(upright("ctrl"))$ at offset $plus.minus f_(upright("REF"))$ frequency-modulates the VCO, generating reference spurs [16]
$ S_(upright("ref")) " (dBc)" & approx 20 log_(10)(frac(K_(upright("VCO")) Delta V_(upright("ctrl")), 2 f_(upright("REF")))) \
  & approx 20 log_(10)(frac(Delta I_(upright("CP")), I_(upright("CP"))) dot frac(tau_(upright("rst")), T_(upright("REF"))) dot N). $
In fractional-$N$ loops, residual phase error from DTC integral nonlinearity $upright("INL")_(upright("DTC"))$ folds shaped $Sigma Delta$ quantization noise into discrete tones whose worst-case power occurs at *near-integer channels* ($alpha_(upright("FCW")) f_(upright("REF")) < omega_(upright("BW"))/2pi$), where the loop provides zero attenuation:
$ S_(upright("frac,NI"))" (dBc)" approx 20 log_(10)(pi f_(upright("out"))  upright("INL")_(upright("DTC,pk"))) - "loop atten." $

At the resonator level, Leeson's heuristic modified by Hajimiri and Lee's impulse sensitivity function (ISF) $Gamma(theta)$ quantifies the phase noise of an oscillator [5], [6]:
$ cal(L)_(upright("VCO"))(Delta f) prop frac(F k T, P_(upright("sig"))) (1 + (frac(f_0, 2 Q_L Delta f))^2) (1 + frac(Delta f_(1/f^3), Delta f)), $
where harmonic shaping flattens the effective dc component $Gamma_(upright("dc"))$ to suppress flicker-noise upconversion ($Delta f_(1/f^3)$). Standard silicon LC tanks deliver oscillator FoMs of $185"–"195" dBc/Hz"$, versus $155"–"168" dBc/Hz"$ for energy-non-storing ring oscillators—a $20"–"30" dB"$ raw deficit that shapes system architecture choice.

To benchmark PLLs uniformly without crediting external frequency multiplication inconsistently, this paper uses the standard jitter–power figure of merit [8]
$ upright("FoM")_(upright("JP")) = 10 log_(10)[frac(P_(upright("DC")), 1 "mW") (frac(sigma_(upright("rms")), 1 "s"))^2] quad "(dB, lower is better)", $
recomputed strictly from raw power and rms jitter. Reference-normalized variants ($upright("FoM")_N = upright("FoM")_(upright("JP")) - 10 log_(10) N$) and tuning-range variants ($upright("FoM")_T$) are stored separately and *never* mixed into $upright("FoM")_(upright("JP"))$.

// =========================================================================
// SECTION III: CORPUS METHODOLOGY & TAXONOMY
// =========================================================================
= III. Corpus Methodology and Taxonomy

== A. Database Construction, Deduplication, and Auditing

Following the database-first discipline of the Michigan WICS ultra-low-power radio survey [2], all figures and tables in this paper compile directly from a version-controlled, machine-readable corpus. Three sources were merged:
1. *Author-curated collection (2003–2022)*: 3,336 raw entries spanning ISSCC, JSSC, TCAS-I, TCAS-II, TMTT, ISCAS, CICC, VLSI, RFIC, ESSCIRC, A-SSCC, TVLSI, and DAC, deduplicated by normalized title into 1,002 PLLs and 90 standalone VCOs.
2. *ETH-EECIS PLL Survey (2020–2026)* [1]: Losslessly integrated across all three repository CSVs (`pll_data.csv`, `pll_data_republished.csv`, and `pll_data_uncategorized.csv`), matching and enriching 228 main entries plus 17 republished conference precursors (preserving exact `[ETH-type: PD–Architecture]` tags for 246 rows without double-counting).
3. *Web-verified recent enrichment (2023–2026)*: Publicly verifiable IEEE abstracts and open-access metadata stored with provenance URLs.

A 2026 structural audit repaired two 35-column shifted CSV rows, cleaned 76 IEEE/LaTeX markup-corrupted titles, merged six exact normalized duplicate pairs, and excluded five non-clock-PLL entries (VCO sensor readouts, CT ADCs, and CDRs) via explicit `non_pll_excluded` flags—never silently deleting rows. Together with 29 simulated-only designs and 9 pure DLLs (`dll_not_pll`), the final audited corpus comprises *1,195 silicon PLL designs* (*1,151 clean entries* for statistical plots) plus 90 VCO entries. Missing fields remain empty (`NR`) and are never imputed; derived values (e.g., tuning-range midpoint, percent tuning range, parsed $upright("PN")@1" MHz"$) carry explicit provenance flags. Venue distribution totals: JSSC 211, ISSCC 202, TCAS-I 101, A-SSCC 100, CICC 100, VLSI 92, RFIC 91, ESSCIRC 87, ISCAS 81, TCAS-II 55, TMTT 38, TVLSI 34, and DAC 3 (Fig. 3(b)).

#figure(
  placement: top,
  scope: "parent",
  image("fig_paper_hero_eth.svg", width: 100%),
  caption: [Fig. 2. Five-dimensional synthesis landscape following ETH-EECIS encoding [1]. (a) Power vs. integrated rms jitter ($n = 596$ clean PLLs): color encodes PD–architecture family, bubble area scales with active silicon area (small fixed dot if NR), filled markers denote LC tanks, hollow markers ring oscillators, circles denote fractional-$N$, and squares denote integer-$N$. Diagonals indicate constant $upright("FoM")_(upright("JP"))$ from $-265$ to $-230" dB"$. (b) Fractional spur vs. $upright("FoM")_(upright("JP"))$ ($n = 186$): shaded lower-left corner highlights the sparse high-purity frontier ($lt.eq -70" dBc"$, $lt.eq -250" dB"$).],
)

#figure(
  placement: top,
  image("fig_paper_fom_corpus.svg", width: 100%),
  caption: [Fig. 3. Temporal view of the corpus. (a) Best, median, and interquartile range (IQR) of $upright("FoM")_(upright("JP"))$ by year (2003–2026), contrasting frontier saturation near $-263" dB"$ with $tilde.op 23" dB"$ median diffusion. (b) Annual corpus coverage grouped by venue tier ($N = 1,195$, collection scope).],
)

== B. Three-Axis Physical Taxonomy and Frontier Audit

As shown in Fig. 1(c), classifying PLLs solely by "analog" versus "digital" obscures how modern hybrids operate. We therefore analyze the corpus across both *nine historical families* (TABLE I) and *three physical axes*: (I) slope- and gain-enhanced feedback loops, (II) time-quantized digital loops, and (III) periodic phase-reset, QNC, and multi-loop topologies. TABLE II audits the ten lowest-$upright("FoM")_(upright("JP"))$ entries in the corpus—deliberately exposing two DLL-titled entries caught by the keyword classifier and one FBAR-referenced design so readers evaluate frontier records with physical scrutiny rather than headline bias.

#figure(
  kind: table,
  placement: top,
  scope: "parent",
  caption: tbl-cap("I", "Comprehensive Quantitative Summary Across Nine PLL Architecture Families (Clean Subset, Recomputed FoM_JP)"),
  text(size: 7.4pt)[
    #table(
      columns: (1.9fr, 0.55fr, 0.55fr, 0.9fr, 0.72fr, 0.72fr, 0.72fr, 0.85fr, 0.85fr, 1.85fr),
      align: (left, right, right, right, right, right, right, right, right, left),
      [*Family*], [*$N_(upright("all"))$*], [*$n_(upright("FoM"))$*], [*Med / Best (dB)*], [*$J_(upright("med"))$ (fs)*], [*$P_(upright("med"))$ (mW)*], [*$A_(upright("med"))$ ($upright("mm")^2$)*], [*Ref Spur (dBc)*], [*Frac Spur (dBc)*], [*Dominant Bottleneck*],
      [Sub-sampling (SSPLL)], [138], [105], [$-248.1$/$-263.3$], [159], [9.2], [0.23], [$-70$ (n=52)], [$-55$ (n=36)], [Lock range, kickback, FLL],
      [Fractional-$N$ (QNC/other)], [59], [29], [$-245.6$/$-261.0$], [110], [14.0], [0.28], [$-69$ (n=17)], [$-58$ (n=27)], [DTC INL & near-int. spur],
      [Injection-locked (ILPLL)], [76], [49], [$-243.6$/$-262.7$], [189], [9.0], [0.14], [$-49$ (n=32)], [$-48$ (n=6)], [Ref. spur & PVT tracking],
      [Cascaded / Dual-loop], [42], [30], [$-243.5$/$-261.9$], [178], [17.1], [0.24], [$-52$ (n=10)], [$-62$ (n=11)], [2-loop power & coupling],
      [MDLL], [20], [18], [$-241.8$/$-254.2$], [630], [2.8], [0.08], [$-51$ (n=7)], [$-53$ (n=6)], [Reset mismatch & $f_(upright("REF"))$],
      [Bang-bang (BB-DPLL)], [65], [41], [$-240.5$/$-261.7$], [295], [9.0], [0.12], [$-66$ (n=11)], [$-58$ (n=18)], [Limit cycle & $K_(upright("BB"))$ drift],
      [Other / Integer-$N$], [187], [58], [$-240.2$/$-262.8$], [357], [9.5], [0.20], [$-64$ (n=37)], [$-56$ (n=6)], [Mixed legacy topologies],
      [ADPLL / TDC-DPLL], [350], [172], [$-237.2$/$-258.5$], [530], [11.9], [0.21], [$-69$ (n=55)], [$-58$ (n=79)], [TDC res./mW & DCO step],
      [CPPLL / Analog], [258], [94], [$-229.8$/$-261.9$], [995], [18.0], [0.52], [$-58$ (n=81)], [$-56$ (n=22)], [$N^2$ CP noise & LPF area],
    )
    #v(-1pt)
    #line(length: 100%, stroke: 0.9pt + black)
  ]
)

#figure(
  kind: table,
  placement: top,
  scope: "parent",
  caption: tbl-cap("II", "Ten Frontier Corpus Entries Ranked by Recomputed FoM_JP (With Classification and Reference Audit)"),
  text(size: 7.4pt)[
    #table(
      columns: (0.8fr, 0.95fr, 0.8fr, 0.8fr, 1.3fr, 3.0fr),
      align: (right, left, right, right, left, left),
      [*$upright("FoM")_(upright("JP"))$*], [*Year / Venue*], [*Power*], [*Jitter*], [*Band / Spur*], [*Architecture & Audit Note*],
      [$-263.3$], [2014 RFIC], [32.8 mW], [12.0 fs], [NR / NR], [60-GHz SSPLL w/ sub-harmonic IL-QVCO [32]],
      [$-263.1$], [2021 VLSI], [12.0 mW], [20.3 fs], [10k–100M / NR], [19-GHz SSPLL, low-noise sampler (Zhao & Razavi) [35]],
      [$-262.8$], [2023 JSSC], [12.0 mW], [20.9 fs], [NR / NR], [20-GHz integer-$N$ PLL, random jitter [36]],
      [$-262.7$], [2019 VLSI], [1.1 mW], [70.0 fs], [NR / $-66$ dBc], [ILPLL w/ SSPD injecting-time self-alignment [39]],
      [$-262.5$], [2019 RFIC], [2.5 mW], [47.4 fs], [NR / NR], [45-GHz SSPLL, $-40$ dBc IPN [33]],
      [$-261.9$], [2003 DAC], [7.0 mW], [30.5 fs], [NR / NR], [Self-biased wide-BW multiplier CPPLL [28]],
      [$-261.9$], [2012 A-SSCC], [11.3 mW], [24.0 fs], [NR / NR], [Cascaded (*audit: DLL-titled entry*)],
      [$-261.7$], [2009 A-SSCC], [25.2 mW], [16.4 fs], [NR / NR], [Bang-bang (*audit: DLL-titled entry*)],
      [$-261.4$], [2024 A-SSCC], [7.0 mW], [32.1 fs], [NR / $-100.6$ dBc], [14-GHz isolated KPD-doubled SSPD SSPLL [34]],
      [$-261.0$], [2021 RFIC], [0.96 mW], [91.0 fs], [NR / NR], [Frac-$N$ (*audit: FBAR acoustic resonator ref.*) [29]],
    )
    #v(-1pt)
    #line(length: 100%, stroke: 0.9pt + black)
  ]
)

// =========================================================================
// SECTION IV: SLOPE- AND GAIN-ENHANCED FEEDBACK LOOPS
// =========================================================================
= IV. Slope- and Gain-Enhanced Feedback Loops

#figure(
  placement: top,
  scope: "parent",
  image("fig_circuit_cp_sspll.svg", width: 100%),
  caption: [Fig. 4. Transistor- and block-level comparison of slope-/gain-enhanced analog loops. (a) Tri-state PFD-CPPLL featuring dual-DFF/AND reset ($tau_(upright("rst"))$), switched $I_(upright("UP")) "/" I_(upright("DN"))$ sources (highlighting mismatch $Delta I_(upright("CP"))$), passive $R_1$–$C_1 parallel C_2$ filter, and $div N$ divider. (b) Sub-sampling PLL (SSPLL) eliminating the divider from the phase path via $S_(upright("samp")) "/" C_(upright("samp"))$ and pulser-gated $G_m$, paired with a dead-zone FLL ($upright("CP")_(upright("aux"))$ off in lock). (c) Sinusoidal VCO zero-crossing slope $K_(upright("SSPD")) = A_(upright("VCO"))omega_(upright("VCO"))$ versus the narrow $plus.minus T_(upright("VCO")) "/" 4$ linear lock window.],
)

== A. Tri-State PFD-CPPLL: Robustness Versus $N^2$ Noise Tax

Fig. 4(a) depicts the canonical tri-state PFD-CPPLL [4], [13]. Two DFFs reset via an AND gate with anti-dead-zone pulse width $tau_(upright("rst"))$ provide theoretically unlimited phase-frequency acquisition range, guaranteeing unconditional lock across extreme PVT shifts and supply transients—the decisive reason CPPLLs remain the industrial workhorse. In our corpus, CPPLLs form the second-largest family ($n = 258$), yet their median $upright("FoM")_(upright("JP"))$ ($-229.8" dB"$, $n = 94$) trails sub-sampling loops by $18.3" dB"$, and their median active area ($0.52" mm"^2$) is more than twice that of SSPLLs or ADPLLs (TABLE I).

The physical cause is twofold. First, the tri-state PFD converts phase into time with low gain ($1/2pi$), so charge-pump thermal/flicker noise injected during $tau_(upright("rst"))$ multiplies by $N^2$ per (3). Suppressing this floor demands milliampere $I_(upright("CP"))$, which forces nanofarad-scale passive $C_1$ to keep loop bandwidth below $f_(upright("REF"))/10$. Second, static UP/DN mismatch $Delta I_(upright("CP"))$ and switch charge injection create reference spurs per (9). Modern frontier CPPLLs break this ceiling via *digital assistance*: foreground/background CP-mismatch calibration cuts $Delta I_(upright("CP"))/I_(upright("CP"))$ from $>5%$ below $0.2%$; reference frequency multipliers raise $f_(upright("REF"))$ to widen usable bandwidth; and dual-DTC-assisted time-amplifying PFDs [27] boost effective PD gain before the charge pump. As proof that an assisted analog loop remains record-capable, the 2025 ISSCC 13-GHz CPPLL achieves $15.8" fs"_(upright("rms"))$ jitter and $-98.5" dBc"$ reference spur ($79.5" mW"$, 65-nm CMOS)—though its power confirms that reaching femtosecond jitter through a PFD remains energy-intensive.

== B. Analog and Digital Sub-Sampling PLLs (SSPLL / D-SSPLL)

Fig. 4(b) replaces the divider-driven PFD with a direct VCO voltage sampler ($S_(upright("samp"))$ and $C_(upright("samp"))$) clocked at $f_(upright("REF"))$ [9]. Because the phase path omits the divider, PD and $G_m$/CP noise undergo *zero $N^2$ amplification*, while the sampler realizes steep slope gain $K_(upright("SSPD")) = A_(upright("VCO"))omega_(upright("VCO"))$ near the VCO zero crossings (Fig. 4(c)). A pulser-gated switch ($tau_p/T_(upright("REF"))$) following $G_m$ independently scales loop bandwidth without raising $C_1$ area or sacrificing phase-noise suppression.

Empirically, SSPLLs ($n = 138$) dominate the corpus efficiency metric: they achieve the *best median $upright("FoM")_(upright("JP"))$ ($-248.1" dB"$, $n = 105$)*, the *lowest median reference spur ($-70" dBc"$, $n = 52$)*, and four of the top ten frontier entries (TABLE II), spanning 60 GHz ($12.0" fs"$, $-263.3" dB"$ [32]), 19 GHz ($20.3" fs"$, $-263.1" dB"$ [35]), and 14 GHz ($32.1" fs"$, $-100.6" dBc"$ ref. spur [34]).

Three circuit hazards define modern SSPLL engineering:
1. *Narrow capture range*: Because $V_(upright("VCO"))(t)$ is monotonic only over $plus.minus T_(upright("VCO"))/4$ (Fig. 4(c)), the main loop cannot acquire frequency or recover from large disturbances. Adding a parallel dead-zone frequency-locked loop (DZ-FLL, orange domain in Fig. 4(b)) shuts off $upright("CP")_(upright("aux"))$ once $|Delta phi| < Delta phi_(upright("DZ"))$, restoring unconditional lock while keeping FLL noise dormant.
2. *Sampling kickback & reference feedthrough*: Switching $S_(upright("samp"))$ injects periodic charge directly onto the LC tank, pulling the VCO and generating reference spurs. Dummy-switch neutralization, source-follower isolation, and isolated KPD-doubled SSPDs [34] push reference spurs below $-90$ to $-100" dBc"$.
3. *Digital hybridization (D-SSPLL)*: Replacing $G_m$/CP and large passive caps with a compact SAR ADC or 1-bit BBPD sampling $C_(upright("samp"))$ yields sub-$-250" dB"$ FoMs at half the area, blurring the boundary between analog sampling and digital control.

// =========================================================================
// SECTION V: TIME-QUANTIZED DIGITAL AND BANG-BANG LOOPS
// =========================================================================
= V. Time-Quantized Digital and Bang-Bang Loops

#figure(
  placement: top,
  scope: "parent",
  image("fig_circuit_adpll_bbpll.svg", width: 100%),
  caption: [Fig. 5. Time-quantized digital PLL architectures. (a) Multi-bit TDC-ADPLL showing inverter-chain/DFF TDC, reference phase accumulator (FCW), $z$-domain proportional–integral (PI) filter, integer counter $R_v$, and segmented DCO ($C_(upright("PVT"))$, $C_(upright("ACQ"))$, $C_(upright("TRK")) + Sigma Delta$ dither). (b) DTC-assisted 1-bit bang-bang DPLL (BB-DPLL) with background LMS correlator tracking $K_(upright("DTC"))$ and INL from $e_(upright("BB"))[k]dot q[k]$; inset shows Bussgang jitter-linearization of the hard sign threshold.],
)

== A. Multi-Bit TDC-ADPLL: Portability Versus the TDC Power Wall

Initiated by Staszewski et al. [7], [15], the ADPLL replaces every analog loop-control element with arithmetic logic (Fig. 5(a)): a reference accumulator integrates the frequency command word (FCW), an inverter-chain/DFF TDC measures fractional phase error $phi_(upright("err"))$, a digital PI filter ($alpha + beta/(1-z^(-1))$) drives the oscillator tuning word (OTW), and a segmented DCO partitions tuning across coarse ($C_(upright("PVT"))$), medium ($C_(upright("ACQ"))$), and fine ($C_(upright("TRK"))$) switched-capacitor banks (typically dithered by a high-speed $Sigma Delta$ loop to break frequency-quantization limit cycles).

ADPLLs represent the *largest architecture family in the corpus ($n = 350$, $29.3%$ of all designs)* and the dominant engine for SoC DVFS clocking, polar transmitters, and multi-standard wireless transceivers. Eliminating nanofarad filter capacitors enables rapid process migration across FinFET nodes, deterministic cycle-counted gear-shifting, and glitch-free digital two-point modulation. However, their median $upright("FoM")_(upright("JP"))$ ($-237.2" dB"$, $n = 172$) and best point ($-258.5" dB"$) trail SSPLLs by $5"–"11" dB"$. Per (5), reducing $Delta t_(upright("TDC"))$ below 1 ps using multi-stage Vernier, gated-ring-oscillator (GRO), or phase-interpolating TDCs consumes substantial switching power and introduces INL/mismatch that folds fractional spurs. Thus, ADPLL research shifted decisively from raw TDC bit-count toward *time-residue reduction via DTCs* and *low-bit hybrid detectors*.

== B. DTC-Assisted 1-Bit Bang-Bang DPLLs

Fig. 5(b) shows the dominant modern answer to the TDC power wall: collapsing the multi-bit TDC to a *single DFF/sense-amplifier 1-bit BBPD* [12], [43], [44]. Alone, a 1-bit detector suffers severe quantization and pattern jitter when exposed to large $Sigma Delta$ phase swings. Pairing the BBPD with a foreground/background-calibrated DTC ahead of sampling cancels the predicted quantization ramp so the comparator operates purely inside its Gaussian random-jitter linear region (inset of Fig. 5(b), Eq. (6)). A minimal LMS correlator multiplies the 1-bit sign stream $e_(upright("BB"))[k]$ against the known quantization word $q[k]$ to track DTC gain and polynomial INL continuously in the background without an auxiliary ADC.

This minimalism pays off empirically: BB-DPLLs ($n = 65$) achieve a *median $upright("FoM")_(upright("JP"))$ of $-240.5" dB"$* ($3.3" dB"$ ahead of multi-bit ADPLLs) at *nearly half the median active area ($0.12" vs. " 0.21" mm"^2$)*, reaching sub-$60" fs"$ jitter and $< -63" dBc"$ fractional spurs at $16"–"18" mW"$ in 28-nm CMOS [31], [43]. Current refinements extend the slicer to 2–3-bit flash or noise-shaping SAR detectors, stabilizing $K_(upright("BB"))$ across PVT and narrowing lock-time penalties caused by limit cycles.

// =========================================================================
// SECTION VI: FRACTIONAL-N SYNTHESIS AND DTC LINEARIZATION
// =========================================================================
= VI. Fractional-$N$ Synthesis and DTC Linearization

#figure(
  placement: top,
  scope: "parent",
  image("fig_circuit_frac_dtc.svg", width: 100%),
  caption: [Fig. 6. Fractional-$N$ quantization-noise cancellation (QNC) and DTC transistor topologies. (a) Time-domain QNC loop pairing a MASH 1-1-1 $Sigma Delta$ modulator and MMD with a quantization-error accumulator ($Sigma e[k]$), LUT/polynomial INL pre-distorter, and LMS gain calibration driving the DTC. (b) Variable-slope switched-capacitor DTC (inverter driving $2^k C$ array): code-dependent $dif V "/" dif t$ creates severe $V_(DD)$ and INL sensitivity. (c) Constant-slope / inverse-constant-slope (ICS) ramp DTC precharging $C_0$ to $V_(upright("DAC"))[D]$ and charging with fixed $I_(upright("ramp"))$ across $V_(upright("th"))$ for code-invariant slew.],
)

#figure(
  placement: top,
  image("fig_paper_family_dist.svg", width: 100%),
  caption: [Fig. 8. Family distributions and era evolution (9-color non-colliding palette). (a) Horizontal quartile box plots of $upright("FoM")_(upright("JP"))$ sorted by median (clean subset). (b) 100% stacked architecture-family share across four eras, documenting the shift from CPPLL dominance (2003–2009) to ADPLL, SSPLL, and cascaded hybrids (2020–2026).],
)

#figure(
  placement: bottom,
  image("fig_paper_jitter_spur_intfrac.svg", width: 100%),
  caption: [Fig. 9. Fractional-$N$ spur and efficiency convergence. (a) Integrated rms jitter vs. fractional spur ($n = 188$); dashed line marks minimum reported Ring-oscillator fractional-$N$ jitter ($188" fs"$). (b) Median and IQR $upright("FoM")_(upright("JP"))$ of integer-$N$ vs. fractional-$N$ loops across four eras: DTC calibration narrows the gap to $1.6" dB"$ in 2020–2026 ($-248.7$ vs. $-247.1" dB"$).],
)

== A. Closing the Integer-$N$ Versus Fractional-$N$ Gap

Classical integer-$N$ synthesizers trade frequency resolution directly against loop bandwidth. Fractional-$N$ $Sigma Delta$ synthesis breaks that trade via a multi-modulus divider (MMD) toggled by a MASH 1-1-1 or single-loop modulator [10], [11], high-pass shaping quantization noise to offsets attenuated by $H_(upright("LP"))(s)$. When shaped noise hits a nonlinear PD or DTC, however, higher-order shaping folds *more* energy back in-band—explaining why MASH-3 remains the practical sweet spot over higher-order modulators.

Fig. 9(b) quantifies the historical payoff of time-domain DTC cancellation (Fig. 6(a)): across the full corpus, fractional-$N$ trails integer-$N$ by $4.5" dB"$ median $upright("FoM")_(upright("JP"))$ ($-241.9$ vs. $-246.4" dB"$). In the modern **2020–2026 era**, calibrated DTCs compress that penalty to just **$1.6" dB"$** ($-247.1" dB"$, $135" fs"$, $14.2" mW"$, $n=156$ vs. $-248.7" dB"$, $82" fs"$, $9.9" mW"$, $n=101$). The remaining penalty is increasingly *area* ($0.240$ vs. $0.169" mm"^2$) and *near-integer spur verification* rather than jitter–power efficiency.

== B. Variable-Slope Versus Constant-Slope / ICS-DTC Circuits

DTC integral nonlinearity dominates the fractional-spur floor via (10). Fig. 6(b) shows the classic *variable-slope switched-capacitor (SC) DTC*: a CMOS inverter charges a binary/thermometer array ($2^k C$). Because output slew $dif V / dif t = I_(upright("inv"))/(C_p + C[D])$ varies inversely with code $D$, the threshold-crossing delay becomes inherently nonlinear and highly sensitive to $V_(DD)$ ripple and switch on-resistance $R_(upright("on"))(V_(upright("DS")))$, producing $1"–"3%$ raw INL that demands wide polynomial LUT pre-distortion.

To suppress nonlinearity *at the physics level*, Fig. 6(c) illustrates the *constant-slope (CS) / inverse-constant-slope (ICS) DTC*: during reset, $C_0$ precharges to a code-dependent voltage $V_(upright("DAC"))[D]$ (or resistor-divider tap); during evaluation, a constant current source $I_(upright("ramp"))$ ramps $C_0$ linearly across a fixed comparator threshold $V_(upright("th"))$, making $dif V / dif t = I_(upright("ramp"))/C_0$ independent of digital code $D$ and cutting raw INL below $0.05%$ [43]. Differential ICS-DTCs, piecewise-parabolic DPD, and fast recursive-least-squares (RLS) algorithms (achieving $5.5"-"mu"s"$ calibration convergence) push near-integer fractional spurs past $-65$ to $-72" dBc"$ while keeping jitter under $60"–"80" fs"$. Even so, Fig. 9(a) reveals a starkly sparse corner below $-70" dBc"$ fractional spur and $<100" fs"$ jitter.

// =========================================================================
// SECTION VII: PERIODIC PHASE-RESET & MULTI-LOOP ARCHITECTURES
// =========================================================================
= VII. Periodic Phase-Reset and Multi-Loop Architectures

#figure(
  placement: top,
  scope: "parent",
  image("fig_circuit_reset_cascaded.svg", width: 100%),
  caption: [Fig. 7. Periodic phase-reset and multi-loop topologies. (a) Injection-locked PLL / clock multiplier (ILPLL/ILCM) showing narrow pulse generator (PG), differential injection switch $M_(upright("inj"))$ across an LC VCO tank ($L, C_(upright("bank")), M_1, M_2$), and slow FTL tracking $omega_(upright("free"))$. (b) Multiplying DLL (MDLL) inserting a 2:1 MUX inside a current-starved VCDL ring to overwrite phase with a clean $f_(upright("REF"))$ edge every $N$ cycles; inset shows the resulting sawtooth phase-variance reset envelope vs. free-running diffusion ($sigma_phi^2 prop t$). (c) Cascaded dual-loop synthesizer splitting low-noise integer multiplication ($upright("PLL")_1$) from fractional-$N$/mmWave synthesis ($upright("PLL")_2$) with optional inter-stage QNC.],
)

== A. Injection-Locked PLLs and Clock Multipliers (ILPLL/ILCM)

Fig. 7(a) injects a narrow pulse $V_(upright("inj"))$ from $f_(upright("REF"))$ directly into a cross-coupled LC tank via switch $M_(upright("inj"))$ [37]–[40]. Because every reference edge resets accumulated oscillator phase error, ILCMs suppress oscillator noise far wider than feedback loop stability permits, with zero high-speed divider in the noise path. In the corpus ($n = 76$), ILPLLs achieve a strong median $upright("FoM")_(upright("JP"))$ of $-243.6" dB"$ and compact median area of $0.14" mm"^2$—especially compelling above 20 GHz where high-speed prescalers burn tens of milliwatts.

The price appears plainly in TABLE I: ILPLLs exhibit the *worst median reference spur ($-49" dBc"$, $n = 32$)* of any family, because periodic injection disturbs the tank every $T_(upright("REF"))$ and any PVT drift separating $omega_(upright("free"))$ from $N omega_(upright("REF"))$ amplifies phase-error-induced spurs. Background frequency-tracking loops (FTLs) using desensitized SSPD alignment [39] now hold $omega_(upright("free"))$ centered in real time, pushing best-case ILCM reference spurs below $-66" to "-70" dBc"$.

== B. Multiplying DLLs (MDLL) and Reference Oversampling (ROS)

Fig. 7(b) realizes time-domain phase resetting without an LC tank: a 2:1 MUX inside a current-starved inverter ring substitutes a clean $f_(upright("REF"))$ edge every $N$-th cycle, truncating the random-walk jitter variance $sigma_phi^2$ into a bounded sawtooth envelope (inset). MDLLs ($n = 20$) occupy the *smallest median active area in the corpus ($0.08" mm"^2$)* and draw the *lowest median power ($2.8" mW"$)*, fitting compact wireline and memory clock multipliers [41], [42]. Their ceiling ($upright("FoM")_(upright("JP"))$ best $-254.2" dB"$, ref. spur median $-51" dBc"$) is set by MUX/delay-line mismatch creating deterministic periodic edge skew at $f_(upright("REF"))$.

Conceptually, *reference oversampling (ROS)* applies the same bounded-accumulation principle from the detector side: generating $M$ delayed reference phases compares oscillator error at $M f_(upright("REF"))$, relaxing the stability limit on loop bandwidth by up to $M times$. Increasingly, modern designs embed IL, MDLL, or ROS blocks *inside* SSPLLs and cascaded loops rather than shipping them as standalone topologies.

== C. Cascaded Dual-Loop and Inter-Stage QNC

Fig. 7(c) acknowledges a hard system reality: a single loop cannot simultaneously optimize reference-noise filtering, fractional resolution, wide bandwidth, and mmWave tank $Q$. Cascaded synthesizers ($n = 42$) assign Stage 1 ($upright("PLL")_1$) to clean up a low-frequency crystal reference to an intermediate frequency $f_(upright("int")) = M f_(upright("REF"))$, enabling Stage 2 ($upright("PLL")_2$) to run a wide-bandwidth fractional-$N$ SSPLL or BB-DPLL with reduced $N$ [45], [46]. Cascaded loops represent the *fastest-growing family in 2020–2026*, delivering a strong median $upright("FoM")_(upright("JP"))$ of $-243.5" dB"$ ($178" fs"$ median jitter) and the *best median fractional spur among major families ($-62" dBc"$, $n = 11$)*. Design discipline centers on two traps: Stage-1 spurs inside Stage-2's bandwidth pass unattenuated, and substrate/magnetic coupling between two co-integrated oscillators demands careful floorplan isolation—otherwise total power ($17.1" mW"$ median) erases the noise gain.

// =========================================================================
// SECTION VIII: CRITICAL BUILDING BLOCKS
// =========================================================================
= VIII. Critical Building Blocks: Resonators, Harmonic Shaping, and Reference Path

#figure(
  placement: top,
  scope: "parent",
  image("fig_circuit_vco_blocks.svg", width: 100%),
  caption: [Fig. 10. Critical resonator and reference-interface building blocks. (a) Class-$upright("F")_(2/3)$ transformer-coupled LC VCO creating dual resonances at $f_0$ and $3f_0$ plus a $2f_0$ tail LC filter ($L_(2f), C_(2f)$); inset illustrates the pseudo-square drain waveform $V_D$ and flattened ISF $Gamma(theta)$ suppressing $1 "/" f$ noise upconversion. (b) Four-core coupled LC VCO network achieving $10 log_(10) M = 6" dB"$ lower phase noise at $4 times$ power. (c) PLL–crystal (PLL-XO) co-design moving the motional RLC crystal and pulse-injection slicer inside the $upright("FoM")_(upright("JP"))$ boundary.],
)

#figure(
  placement: top,
  image("fig_paper_osc_tuning.svg", width: 100%),
  caption: [Fig. 11. Oscillator and tuning-range trade-offs (clean subset). (a) LC tank ($n = 248$, median $-248.4" dB"$) vs. ring oscillator ($n = 108$, median $-236.0" dB"$): a $12.4" dB"$ system-level gap after prioritizing explicit `oscillator` metadata over title keywords. (b) Tuning range (%) vs. rms jitter (fs) across four eras, confirming the persistent bandwidth–noise antagonism.],
)

== A. LC VCO Scaling: Harmonic Shaping, $M$-Core Coupling, and the LC–Ring Gap

Fig. 11(a) quantifies the system-level consequence of Leeson's physics (11): across the clean subset prioritizing verified `oscillator` labels, **LC-tank PLLs ($n = 248$) achieve a median $upright("FoM")_(upright("JP"))$ of $-248.4" dB"$ versus $-236.0" dB"$ for ring-oscillator loops ($n = 108$)**—a **$12.4" dB"$ deficit**, roughly half the raw $20"–"30" dB"$ standalone oscillator gap because ring loops compensate with wider bandwidths and phase resetting.

To push LC tanks past $190" dBc/Hz"$ oscillator FoM despite shrinking supply headroom ($V_(DD) lt.eq 0.9" V"$), modern designs deploy three circuit techniques depicted in Fig. 10(a)–(b):
- *Class-$upright("F")_(2/3)$ harmonic shaping* [25], [26]: A magnetically coupled transformer ($k$) introduces a secondary tank resonance near $3f_0$ to flatten the drain waveform into a pseudo-square wave while a $2f_0$ tail filter ($L_(2f), C_(2f)$) presents high impedance to second-harmonic current, suppressing $1/f$ noise upconversion and flicker corner $Delta f_(1/f^3)$.
- *Series-resonance and common-mode resonance tuning*: Decouples tank swing from $V_(DD)$ and aligns the common-mode $2f_0$ resonance automatically against PVT drift [31].
- *$M$-core coupling*: Synchronizing $M$ identical LC cores (Fig. 10(b)) lowers total phase noise by $10 log_(10) M" dB"$ ($6" dB"$ for $M = 4$) at $M times$ power and area, bypassing the minimum realizable inductance floor for sub-30-fs synthesis.

Meanwhile, Fig. 11(b) demonstrates that wide tuning range and low jitter remain antagonistic: wide switched-capacitor banks degrade tank $Q$ through switch $R_(upright("on"))$, and high $K_(upright("VCO"))$ magnifies control-line noise and spurs.

== B. Supply-Immune Rings and PLL–Crystal Co-Design

Ring oscillators dominate $<3" GHz"$ SoCs, synthesizable loops, and compact IoT radios because of area efficiency, octave-plus tuning, intrinsic multiphase generation, and magnetic-coupling immunity. Recent power-gated and supply-sensitivity-compensated ring architectures achieve sub-$80" fs"$ jitter even under $3"–"5" mV"_(upright("pp"))$ sinusoidal supply ripples.

At the opposite boundary of the system, ultra-low-jitter loops increasingly hit the *reference noise floor*. Standard laboratory generators mask this limitation; real chips rely on quartz crystals (XTALs) whose motional RLC tank ($L_m, C_m, R_m parallel C_0$, Fig. 10(c)) requires driving power. *PLL–XO co-design* [50] integrates a pulse-injection XO driver directly with the PLL and reports **54.5–63.3 fs jitter including XO power and noise** ($-255.2" dB"$ $upright("FoM")_(upright("JP"))$ at ISSCC 2025), establishing a more honest system benchmark. Acoustic BAW/FBAR resonators [29], [48] offer even higher $Q dot f$ products, enabling sub-milliwatt $-261" dB"$ fractional-$N$ operation (TABLE II).

// =========================================================================
// SECTION IX: STRATIFIED CROSS-CORPUS BENCHMARKING
// =========================================================================
= IX. Quantitative Cross-Corpus Benchmarking

#figure(
  placement: top,
  scope: "parent",
  image("fig_paper_node_band.svg", width: 100%),
  caption: [Fig. 12. Stratified cross-corpus scaling analysis (clean subset). (a) CMOS process-node scaling: median and best $upright("FoM")_(upright("JP"))$ versus digital-architecture share (%), revealing a median sweet spot at 28–45 nm ($-245.4" dB"$). (b) Active silicon area vs. process node with median trendline illustrating the passive inductor/capacitor floor near $0.1" mm"^2$. (c) Carrier-frequency band stratification: median $upright("FoM")_(upright("JP"))$ peaks at 10–25 GHz ($-247.6" dB"$), while median power climbs from $5.9" mW"$ ($<3" GHz"$) to $55.8" mW"$ ($gt.eq 60" GHz"$).],
)

== A. CMOS Process-Node Scaling and the 28–45 nm Sweet Spot

Stratifying the clean corpus across five CMOS generations (TABLE III, Fig. 12(a)) uncovers a striking non-monotonic trend. Moving from $gt.eq 130" nm"$ ($-230.0" dB"$) through 65–90 nm ($-238.9" dB"$) to **28–45 nm yields a $15.4" dB"$ median $upright("FoM")_(upright("JP"))$ improvement**, peaking at **$-245.4" dB"$** ($176" fs"$ median jitter, $n = 215$) alongside a jump in digital-loop share from $20%$ to $51%$. Beyond 28 nm, however, median $upright("FoM")_(upright("JP"))$ *retreats slightly* to $-239.0" dB"$ at 12–22 nm and $-240.9" dB"$ at $lt.eq 7" nm"$ FinFET, where shrinking supply headroom ($0.7"–"0.8" V"$), elevated flicker noise, and degraded varactor $Q$ offset faster digital logic—driving ring-oscillator share up to $38%$ at $lt.eq 7" nm"$.

Fig. 12(b) confirms the *end of passive area scaling*: median active area compresses nearly $8 times$ from $0.724" mm"^2$ ($gt.eq 130" nm"$) to $0.094" mm"^2$ (12–22 nm), then flattens near $0.131" mm"^2$ at $lt.eq 7" nm"$ because spiral inductors and loop-filter capacitors follow Maxwell's equations rather than Moore's Law.

== B. Carrier-Frequency Band Stratification

Frequency stratification (TABLE III, Fig. 12(c)) separates physics cleanly across five regimes:
- *$<3" GHz"$ (IoT / SoC)*: Lowest median power ($5.9" mW"$), widest tuning range ($37.5%$), balanced LC/ring split ($49%$ LC), but high median jitter ($1,616" fs"$) giving $-230.8" dB"$ median $upright("FoM")_(upright("JP"))$.
- *$3"–"10" GHz"$ (Sub-6G / Wi-Fi)*: Balanced sweet spot for DTC-assisted BB-DPLLs and ADPLLs ($-243.8" dB"$, $203" fs"$, $78%$ LC).
- *$10"–"25" GHz"$ (Ku/K / SerDes / 5G-IF)*: **Global efficiency peak ($-247.6" dB"$ median, $104" fs"$ jitter, $91%$ LC)**, where inductor footprint shrinks cleanly while prescaler power stays manageable and top-metal $Q$ peaks.
- *$25"–"60" GHz"$ & $gt.eq 60" GHz"$ (mmWave / W/D-band)*: **$100%$ LC tanks**. Median power surges from $24.1" mW"$ to **$55.8" mW"$** as high-speed prescalers, buffers, and lower varactor $Q$ eat into budget, pulling median $upright("FoM")_(upright("JP"))$ back to $-240.7" dB"$ and shrinking tuning range to $10.8%$.

#figure(
  kind: table,
  placement: top,
  caption: tbl-cap("III", "Process-Node and Carrier-Band Stratification (Clean Subset)"),
  text(size: 7.0pt)[
    #table(
      columns: (1.55fr, 0.45fr, 0.85fr, 0.65fr, 0.62fr, 0.68fr),
      align: (left, right, right, right, right, right),
      [*Stratum*], [*$n$*], [*FoM Med/Best*], [*$P$ (mW)*], [*$J$ (fs)*], [*LC / Dig.*],
      [Node $gt.eq 130" nm"$], [255], [$-230.0$/$-261.9$], [16.5], [946], [78%/20%],
      [Node 65–90 nm], [387], [$-238.9$/$-263.3$], [10.0], [405], [68%/43%],
      [Node 28–45 nm], [269], [$-245.4$/$-263.1$], [11.5], [176], [82%/51%],
      [Node 12–22 nm], [50], [$-239.0$/$-258.0$], [10.1], [268], [69%/54%],
      [Node $lt.eq 7" nm"$], [22], [$-240.9$/$-261.0$], [12.6], [154], [62%/27%],
      [Band $<3" GHz"$], [343], [$-230.8$/$-262.7$], [5.9], [1,616], [49%/—],
      [Band 3–10 GHz], [295], [$-243.8$/$-261.0$], [10.9], [203], [78%/—],
      [Band 10–25 GHz], [136], [$-247.6$/$-263.1$], [18.5], [104], [91%/—],
      [Band 25–60 GHz], [82], [$-245.6$/$-262.5$], [24.1], [110], [100%/—],
      [Band $gt.eq 60" GHz"$], [60], [$-240.7$/$-263.3$], [55.8], [112], [100%/—],
    )
    #v(-1pt)
    #line(length: 100%, stroke: 0.9pt + black)
  ]
)

== C. Four-Era Diffusion Dynamics (2003–2026)

TABLE IV distills 23 years of silicon PLL evolution into four eras. Median jitter dropped over *$10 times$* ($1,350 arrow.r 130" fs"$) while median power moved little ($17.5 arrow.r 12.6" mW"$, dipping to $7.8" mW"$ during the 2015–2019 IoT wave): *the community spent virtually all efficiency gains on lower jitter rather than lower power*. Simultaneously, best-in-era $upright("FoM")_(upright("JP"))$ barely shifted after 2010 ($-263.3$, $-262.7$, $-263.1" dB"$), confirming that diffusion—not record-breaking—defines modern progress.

#figure(
  kind: table,
  placement: bottom,
  caption: tbl-cap("IV", "Era-by-Era Evolution of Clean PLL Subset (2003–2026)"),
  text(size: 7.2pt)[
    #table(
      columns: (1.02fr, 0.42fr, 0.82fr, 0.82fr, 0.92fr, 0.86fr),
      align: (left, right, right, right, right, right),
      [*Era*], [*$n$*], [*Med. FoM*], [*Best FoM*], [*Med. Jitter*], [*Med. Power*],
      [2003–2009], [177], [$-225.7$], [$-261.9$], [1,350 fs], [17.5 mW],
      [2010–2014], [319], [$-229.4$], [$-263.3$], [1,390 fs], [13.0 mW],
      [2015–2019], [330], [$-237.1$], [$-262.7$], [495 fs], [7.8 mW],
      [2020–2026], [325], [$-247.2$], [$-263.1$], [130 fs], [12.6 mW],
    )
    #v(-1pt)
    #line(length: 100%, stroke: 0.9pt + black)
  ]
)

// =========================================================================
// SECTION X: REPORTING AUDIT, SELECTION & FRONTIERS
// =========================================================================
= X. Reporting Audit, Selection Rules, and Frontiers

#figure(
  placement: top,
  image("fig_paper_reporting_spur.svg", width: 100%),
  caption: [Fig. 13. Literature transparency audit. (a) Parameter reporting completeness across all 1,195 PLLs (bars $<30%$ highlighted in vermillion). (b) Best reported reference and fractional spur frontier by year (2003–2026), showing slow frontier movement gated by reporting selectivity.],
)

== A. Reporting Audit, Failure Modes, and Band-Label Check

Fig. 13(a) exposes an uncomfortable asymmetry: papers almost always report process ($85%$), power ($80%$), and output frequency ($79%$), yet omit *reference spurs ($26%$)*, *fractional spurs ($18%$)*, and *jitter integration bandwidth ($5.4%$)*! A jitter number without its integration band—commonly varying between 1 kHz–100 MHz and 10 kHz–30 MHz—is incomplete as an engineering specification.

Two recurring data-integrity failure modes were uncovered during corpus verification:
1. *ps/fs unit mixing*: Entering picoseconds into femtosecond spreadsheet columns produces FoMs *$60" dB"$ too optimistic* (e.g., $-285" dB"$). Screening at $upright("FoM")_(upright("JP")) < -265" dB"$ caught and flagged every such error against source papers.
2. *Unlabeled $upright("FoM")_N$/$upright("FoM")_T$ substitution*: Reference-normalized metrics improve headline scores by $5"–"15" dB"$ on the same chip and are routinely quoted without subscripts.

To test whether missing integration bands invalidate our conclusions, we isolated the *band-labeled subset* ($n = 63$, $10.6%$ of designs reporting both $P$ and $sigma_(upright("rms"))$): its median $upright("FoM")_(upright("JP"))$ is **$-240.6" dB"$ vs. $-240.5" dB"$** for unlabeled entries, and its best point is **$-263.1" dB"$ (10 kHz–100 MHz) vs. $-263.3" dB"$** overall. Thus, frontier saturation is *not* an artifact of missing integration-band labels, though individual head-to-head rankings still demand matched bands.

== B. Application Mapping and Minimum Reporting Protocol

TABLE V maps six major system applications to their optimal PLL family and typical specifications—demonstrating why *no single family wins two rows*, ensuring all nine topologies coexist. For practitioners selecting a loop: (1) gate by *worst-case near-integer spur* before jitter; (2) price crystal/reference power and noise; (3) budget calibration power, area, and convergence time; (4) verify relock recovery time after a stated disturbance; and (5) default to digital assistance in $lt.eq 28" nm"$ nodes.

For future papers, we propose a zero-silicon-cost *six-point minimum reporting set*: (i) integrated jitter with exact integration band and reference noise source; (ii) worst-case fractional spur across channels *including near-integer*; (iii) reference spur and offset; (iv) lock and relock time; (v) tuning range with jitter corner stated; and (vi) calibration/reference power included or explicitly separated alongside the written FoM equation.

#figure(
  kind: table,
  placement: top,
  scope: "parent",
  caption: tbl-cap("V", "Application-Driven PLL Architecture Selection Matrix and Typical Target Specifications"),
  text(size: 7.4pt)[
    #table(
      columns: (1.25fr, 1.9fr, 0.85fr, 0.95fr, 0.95fr, 1.9fr),
      align: (left, left, center, center, center, left),
      [*Application*], [*Preferred Architecture*], [*Jitter (rms)*], [*Spur (dBc)*], [*Lock / Area*], [*Primary Bottleneck*],
      [5G / 6G FR1–FR2 LO], [Frac-$N$ SSPLL / Cascaded + LC], [30–200 fs], [$-65$ to $-85$], [5–20 $mu$s / med.], [Near-int. DTC spur & EVM],
      [112/224G PAM4 SerDes], [Int-$N$ SSPLL / BB-DPLL + LC], [40–120 fs], [$-60$ to $-75$], [Fast / small], [Multi-phase skew & RJ floor],
      [SoC DVFS Clocking], [ADPLL / MDLL + Ring DCO], [0.5–3 ps], [$-45$ to $-60$], [$<1 mu$s / tiny], [Supply droop & glitch-free slew],
      [77-GHz FMCW Radar], [2-pt Mod. Frac-$N$ DPLL + LC], [50–150 fs], [$-60$ to $-75$], [Fast chirp], [$<0.1%$ chirp linearity & slope],
      [Sub-mW IoT / BLE], [ILCM / Frac-ADPLL + Ring], [0.8–3 ps], [$-50$ to $-65$], [$<5 mu$s / tiny], [Energy/lock & sub-0.5-V PVT],
      [4-K Quantum Control], [Cryo Frac-$N$ SS/DPLL + LC], [50–200 fs], [$-65$ to $-80$], [Power-capped], [4-K device models & self-heat],
    )
    #v(-1pt)
    #line(length: 100%, stroke: 0.9pt + black)
  ]
)

== C. Emerging Frontiers (2025 and Beyond)

Five trends define the coming decade: (1) *Cascaded inter-stage QNC* turning fractional spur suppression into a matching problem; (2) *PLL–XO and BAW/FBAR acoustic co-design* [29], [50] internalizing the reference noise floor; (3) *Supply-insensitive DTCs* removing the dominant uncalibratable jitter path under FinFET supply ripple; (4) *Fully synthesizable standard-cell DPLLs* trading $5"–"10" dB"$ of FoM for dramatic analog design-time reduction; and (5) *Cryogenic 4-K PLLs* [49] and *physics-guided ML/LMS calibration* accelerating pre-distortion convergence without sacrificing deterministic stability bounds.

// =========================================================================
// SECTION XI: CONCLUSION
// =========================================================================
= XI. Conclusion

Across 1,195 published silicon PLLs (2003–2026), three overarching conclusions hold. First, *architecture evolution follows system noise bottlenecks*: CPPLLs surrendered FoM efficiency ($-229.8" dB"$ median) to retain unconditional lock; SSPLLs eliminated $N^2$ detector multiplication to claim the efficiency crown ($-248.1" dB"$ median); ADPLLs won volume and cross-node portability ($350$ designs); bang-bang loops bypassed the TDC power wall; ILCMs and MDLLs harnessed periodic phase resetting; and cascaded loops decomposed conflicting specifications across two stages. Second, *the frontier has saturated near $-263" dB"$ while medians diffused $23" dB"$*, peaking at 28–45 nm ($-245.4" dB"$) and 10–25 GHz ($-247.6" dB"$), with calibrated DTCs shrinking the integer/fractional gap to $1.6" dB"$. Third, *reporting honesty now limits benchmarking more than detector gain*. Adopting the six-point reporting protocol—backed by open, continuously audited datasets—offers the highest-leverage advance available to the frequency-synthesis community today.

#heading(level: 1, numbering: none)[Acknowledgment]
#par(first-line-indent: 0pt)[
  This survey builds upon the open-source ETH-EECIS PLL Survey by Parham Davami and Taekwang Jang (MIT License) [1], whose three CSV datasets are integrated losslessly with attribution, and follows the database-first curation methodology of the Michigan WICS Ultra-Low-Power Radio Survey by David D. Wentzloff [2]. The review framing draws inspiration from Chan *et al.* [3].
]

// =========================================================================
// REFERENCES (IEEE Transactions style, hanging indent)
// =========================================================================
#heading(level: 1, numbering: none)[References]
#text(size: 7.15pt)[
  #set par(leading: 0.43em, spacing: 0.21em, first-line-indent: 0pt, hanging-indent: 1.55em)
  [1] P. Davami and T. Jang, "Phase-Locked Loops (PLL) Performance Survey," ETH-EECIS, 2025. [Online]. Available: https://github.com/ETH-EECIS/PLL-Survey

  [2] D. D. Wentzloff, "Ultra-Low Power Radio Survey," Univ. of Michigan WICS. [Online]. Available: https://eecs.umich.edu/wics/low_power_radio_survey.html

  [3] C.-H. Chan *et al.*, "Trending IC design directions in 2022," *J. Semicond.*, vol. 43, no. 7, p. 071401, Jul. 2022.

  [4] F. M. Gardner, "Charge-pump phase-lock loops," *IEEE Trans. Commun.*, vol. 28, no. 11, pp. 1849–1858, Nov. 1980.

  [5] D. B. Leeson, "A simple model of feedback oscillator noise spectrum," *Proc. IEEE*, vol. 54, no. 2, pp. 329–330, Feb. 1966.

  [6] A. Hajimiri and T. H. Lee, "A general theory of phase noise in electrical oscillators," *IEEE J. Solid-State Circuits*, vol. 33, no. 2, pp. 179–194, Feb. 1998.

  [7] R. B. Staszewski *et al.*, "All-digital PLL and transmitter for mobile phones," *IEEE J. Solid-State Circuits*, vol. 40, no. 12, pp. 2469–2482, Dec. 2005.

  [8] X. Gao, E. A. M. Klumperink, P. F. J. Geraedts, and B. Nauta, "Jitter analysis and a benchmarking figure-of-merit for phase-locked loops," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 56, no. 2, pp. 117–121, Feb. 2009.

  [9] X. Gao, E. A. M. Klumperink, M. Bohsali, and B. Nauta, "A low noise sub-sampling PLL in which divider noise is eliminated and PD/CP noise is not multiplied by $N^2$," *IEEE J. Solid-State Circuits*, vol. 44, no. 12, pp. 3253–3263, Dec. 2009.

  [10] M. H. Perrott, T. L. Tewksbury, and C. G. Sodini, "A 27-mW CMOS fractional-$N$ synthesizer using digital compensation for 2.5-Mb/s GFSK modulation," *IEEE J. Solid-State Circuits*, vol. 32, no. 12, pp. 2048–2060, Dec. 1997.

  [11] M. H. Perrott, M. D. Trott, and C. G. Sodini, "A modeling approach for $Sigma$-$Delta$ fractional-$N$ frequency synthesizers allowing straightforward noise analysis," *IEEE J. Solid-State Circuits*, vol. 37, no. 8, pp. 1028–1038, Aug. 2002.

  [12] D. Tasca *et al.*, "A 2.9–4.0-GHz fractional-$N$ digital PLL with bang-bang phase detector and 560 fs rms jitter at 4.5 mW power," *IEEE J. Solid-State Circuits*, vol. 46, no. 12, pp. 2745–2758, Dec. 2011.

  [13] F. M. Gardner, *Phaselock Techniques*, 3rd ed. Hoboken, NJ, USA: Wiley, 2005.

  [14] R. E. Best, *Phase-Locked Loops: Design, Simulation, and Applications*, 6th ed. New York, NY, USA: McGraw-Hill, 2007.

  [15] R. B. Staszewski and P. T. Balsara, *All-Digital Frequency Synthesizer in Deep-Submicron CMOS*. Hoboken, NJ, USA: Wiley, 2006.

  [16] B. Razavi, *Design of CMOS Phase-Locked Loops: From Circuit Level to Architecture Level*. Cambridge, U.K.: Cambridge Univ. Press, 2020.

  [17] W. R. Bennett, "Spectra of quantized signals," *Bell Syst. Tech. J.*, vol. 27, no. 3, pp. 446–472, Jul. 1948.

  [18] S. R. Norsworthy, R. Schreier, and G. C. Temes, Eds., *Delta-Sigma Data Converters: Theory, Design, and Simulation*. New York, NY, USA: IEEE Press, 1997.

  [19] A. A. Abidi, "Phase noise and jitter in CMOS ring oscillators," *IEEE J. Solid-State Circuits*, vol. 41, no. 8, pp. 1803–1816, Aug. 2006.

  [20] D. A. Johns and K. Martin, *Analog Integrated Circuit Design*, 2nd ed. Hoboken, NJ, USA: Wiley, 2008.

  [21] J. A. Crawford, *Frequency Synthesizer Design Handbook*. Norwood, MA, USA: Artech House, 1994.

  [22] T. H. Lee, *The Design of CMOS Radio-Frequency Integrated Circuits*, 2nd ed. Cambridge, U.K.: Cambridge Univ. Press, 2004.

  [23] J. Craninckx and M. S. J. Steyaert, "A 1.8-GHz low-phase-noise CMOS VCO using optimized hollow spiral inductors," *IEEE J. Solid-State Circuits*, vol. 32, no. 5, pp. 736–744, May 1997.

  [24] A. Hajimiri and T. H. Lee, "Design issues in CMOS differential LC oscillators," *IEEE J. Solid-State Circuits*, vol. 34, no. 5, pp. 717–724, May 1999.

  [25] P. Andreani, X. Wang, L. Vandi, and A. Fard, "A study of phase noise in Colpitts and LC-tank CMOS oscillators," *IEEE J. Solid-State Circuits*, vol. 40, no. 5, pp. 1107–1118, May 2005.

  [26] E. Hegazi, H. Sjöland, and A. A. Abidi, "A filtering technique to lower LC oscillator phase noise," *IEEE J. Solid-State Circuits*, vol. 36, no. 12, pp. 1921–1930, Dec. 2001.

  [27] Z. Ye, X. Geng, Y. Xiao, Q. Xie, and Z. Wang, "A sub-50-$upright("fs")_(upright("rms"))$ jitter fractional-$N$ CPPLL based on a dual-DTC-assisted time-amplifying PFD with cascadable DTC nonlinearity compensation," *IEEE J. Solid-State Circuits*, 2024.

  [28] J. G. Maneatis, "Self-biased high-bandwidth low-jitter 1-to-4096 multiplier clock generator PLL," in *Proc. DAC*, 2003.

  [29] D. Yang, D. Murphy, and H. Darabi, "An FBAR driven $-261" dB"$ FOM fractional-$N$ PLL," in *Proc. IEEE RFIC Symp.*, 2021.

  [30] D.-S. Kim and D.-K. Jeong, "A 1.35-GHz all-digital fractional-$N$ PLL with adaptive loop gain controller and fractional divider," in *Proc. IEEE A-SSCC*, 2009.

  [31] S. Gallucci *et al.*, "A low-noise digital PLL with an adaptive common-mode resonance tuning technique for voltage-biased oscillators," *IEEE J. Solid-State Circuits*, 2025.

  [32] T. Siriburanon *et al.*, "A 60-GHz sub-sampling frequency synthesizer using sub-harmonic injection-locked quadrature oscillators," in *Proc. IEEE RFIC Symp.*, 2014.

  [33] S. Lee, "A $-40"-dBc"$ integrated-phase-noise 45-GHz sub-sampling PLL with 3.9-dBm output and 2.1% DC-to-RF efficiency," in *Proc. IEEE RFIC Symp.*, 2019.

  [34] Y. Xu *et al.*, "A 13.75–14.75-GHz 32.1-$upright("fs")_(upright("rms"))$ jitter $-100.6"-dBc"$ reference spur $-261.4"-dB"$ FoM sub-sampling PLL using a KPD-doubled isolated SSPD," in *Proc. IEEE A-SSCC*, 2024.

  [35] Y. Zhao and B. Razavi, "A 19-GHz PLL with 20.3-fs jitter," in *Proc. IEEE Symp. VLSI Circuits*, 2021.

  [36] Y. Zhao, M. Forghani, and B. Razavi, "A 20-GHz PLL with 20.9-fs random jitter," *IEEE J. Solid-State Circuits*, 2023.

  [37] R. Adler, "A study of locking phenomena in oscillators," *Proc. IRE*, vol. 34, no. 6, pp. 351–357, Jun. 1946.

  [38] B. Razavi, "A study of injection locking and pulling in oscillators," *IEEE J. Solid-State Circuits*, vol. 39, no. 9, pp. 1415–1424, Sep. 2004.

  [39] H. Zhang *et al.*, "0.2-mW 70-$upright("fs")_(upright("rms"))$-jitter injection-locked PLL using de-sensitized SSPD-based injecting-time self-alignment," in *Proc. IEEE Symp. VLSI Circuits*, 2019.

  [40] H. Choi and S. Cho, "A 7.5-GHz subharmonic injection-locked clock multiplier featuring a $120 times$ multiplying factor and 92.3-fs rms jitter," *IEEE J. Solid-State Circuits*, 2024.

  [41] D.-E. Jhou, W.-S. Chang, and T.-C. Lee, "A 5.12-GHz fractional-$N$ frequency synthesizer with an LC-VCO-based MDLL," in *Proc. IEEE Symp. VLSI Circuits*, 2017.

  [42] A. Santiccioli *et al.*, "A 1.6-to-3.0-GHz fractional-$N$ MDLL with a DTC range-reduction technique achieving 397-fs jitter at 2.5-mW power," *IEEE J. Solid-State Circuits*, 2019.

  [43] S. M. Dartizio *et al.*, "A 12.9-to-15.1-GHz digital PLL based on a bang-bang phase detector with adaptively optimized noise shaping," *IEEE J. Solid-State Circuits*, 2022.

  [44] A. Santiccioli *et al.*, "A 66-$upright("fs")_(upright("rms"))$ jitter 12.8-to-15.2-GHz fractional-$N$ bang-bang PLL with digital frequency-error recovery," in *Proc. IEEE ISSCC*, 2020.

  [45] J. Chang *et al.*, "A 0.7-V 26.2–28.5-GHz dual-loop double-sampling PLL with floating-capacitor OTA based Gm-CP achieving 45.4-$upright("fs")_(upright("rms"))$ jitter," in *Proc. IEEE CICC*, 2025.

  [46] J. Jung *et al.*, "A 60-GHz low-noise mmWave divider-less fractional-$N$ cascaded PLL achieving $-250.2"-dB"$ $upright("FoM")_J$ in 28-nm CMOS," *IEEE J. Solid-State Circuits*, 2026.

  [47] B. Razavi, "A study of phase noise in CMOS oscillators," *IEEE J. Solid-State Circuits*, vol. 31, no. 3, pp. 331–343, Mar. 1996.

  [48] B. Bahr *et al.*, "Near-field-coupled bondless BAW oscillators in WCSP package with 46-fs jitter," in *Proc. IEEE RFIC Symp.*, 2021.

  [49] J. Gong, E. Charbon, F. Sebastiano, and M. Babaie, "A 2.7-mW 45-$upright("fs")_(upright("rms"))$-jitter cryogenic dynamic-amplifier-based PLL for quantum computing," in *Proc. IEEE CICC*, 2021.

  [50] C. Livanelioglu *et al.*, "A 4.6-GHz 54.5-$upright("fs")_(upright("rms"))$ PLL-XO co-design featuring a pulse-injection XO driver," *IEEE J. Solid-State Circuits*, 2025.

  [51] S. Kumar *et al.*, "A ping-pong charge-sharing locking PLL with implicit reference doubling and simultaneous frequency/duty-cycle calibrations," *IEEE J. Solid-State Circuits*, 2025.

  [52] ai4icer, "Phase-Locked Loop Survey dataset (1,195 silicon PLL designs, 2003–2026)," 2026. [Online]. Available: https://github.com/ai4icer/phase-locked-loop-survey
]

// =========================================================================
// APPENDICES A & B
// =========================================================================
#heading(level: 1, numbering: none)[Appendix A: Dataset Schema and Reproducibility]
#par(first-line-indent: 0pt)[
  #text(size: 8.1pt)[
    Each row of `data/pll_vco_unified.csv` (mirrored identically in `pll_survey_unified.sqlite` and `pll_survey_workbook.xlsx`) stores 34 fields: topic (`PLL`/`VCO`), venue, `venues_all`, year, authors, institution, title, architecture/technique strings, `oscillator`, `int_frac`, `f_ref_mhz`, `f_test_ghz`, `f_center_ghz`, `f_min_ghz`, `f_max_ghz`, `tuning_range_pct`, `power_mw`, `vdd_v`, `jitter_fs`, `jitter_integration`, `fom_jp_db`, `pn_raw`, `pn_1mhz_dbc_hz`, `frac_spur_dbc`, `ref_spur_dbc`, `process_nm`, `area_mm2`, `fom_reported_db`, `simulated`, `notes` (preserving `[ETH-type: ...]`, `FOM_N`, `N`, and source URLs), `quality_flag`, and `n_sources`. Running `repair_csv.py`, `merge_eth_survey.py`, `apply_corrections.py`, `supplement_missing.py`, `make_eth_plots.py`, `make_jssc_schematics.py`, `make_paper_figures.py`, and `verify_database.py --offline` reproduces every figure, table, and checksum identically from scratch.
  ]
]

#heading(level: 1, numbering: none)[Appendix B: Classification Rules and Known Limitations]
#par(first-line-indent: 0pt)[
  #text(size: 8.1pt)[
    Historical nine-family labels evaluate regexes in specificity order: cascaded, sub-sampling, injection-locked, MDLL, bang-bang, ADPLL/DPLL, CPPLL/analog, fractional-$N$ (other), and other/integer-$N$. ETH-EECIS comparison plots (`Power_Jitter.svg`, Fig. 2) prioritize exact `[ETH-type: PD–Architecture]` tags when present. Four limitations remain: (1) uneven venue/year collection scope (not a census); (2) abstract-level coverage for some 2023–2026 entries; (3) hybrid overlap (e.g., two DLL-titled frontier entries noted in TABLE II); and (4) missing jitter integration bands in $94.6%$ of entries, mitigated by our band-labeled subset check ($n = 63$: $-240.6$ vs. $-240.5" dB"$).
  ]
]
