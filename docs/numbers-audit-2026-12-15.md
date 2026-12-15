# Paper numbers audit — 2026-12-15

Recomputed from data/processed/pll_vco_unified.csv (1,196 PLL, clean
subset excludes simulated/DLL/FoM-suspect) with the redraw_figures
classifier, and compared against paper/pll-survey.typ.

Verified unchanged: total 1,196; 2023+ 153; venue counts (JSSC 209,
ISSCC 202, TCAS-I 105, A-SSCC 100, CICC 98, VLSI 93, RFIC 91,
ESSCIRC 87, ISCAS 81, TCAS-II 55, TMTT 38, TVLSI 34, DAC 3);
simulated 29; DLL 9; multi-venue 162; reporting rates (band 5.3%,
frac spur 17.6%, ref spur 24.2%); median FoM 2010 −226.9, 2025 −249.8,
2026 −250.8 dB; best jitter 15.8 fs (2025); family counts except Other.

Corrected in paper:
- Other/int-N count 189 → 188 (duplicate merge), median FoM
  −240.5 → −239.6 dB.
- Injection-locked median −244.0 (n=48) → −243.6 (n=49);
  cascaded −243.1 → −243.2; bang-bang −240.1 (n=38) → −240.7 (n=40);
  CPPLL −229.8 → −229.7; ADPLL n=169 → 173 (median unchanged).
- LC vs ring: −247.5 (n=182) vs −235.8 (n=147), "12 dB gap" →
  −247.5 (n=178) vs −240.4 (n=127), 7 dB gap (abstract, text, caption).
- Median jitter "665 fs to 76 fs" matched no year; corrected to
  1,275 fs (2010) to 76 fs (2025).

References: placeholder entries [9]–[11] replaced with verified
papers (Gao et al. JSSC 2009 sub-sampling; Perrott et al. JSSC 1997
and 2002 fractional-N; Tasca et al. JSSC 2011 bang-bang); DOIs and
page ranges added for [3]–[12], URLs for [1]–[2], all checked against
Crossref. Paper recompiled, still 20 pages.
