# Database verification report (2026-12-15)

Method: (1) internal consistency over all 1,197 PLL rows — FoM recomputed
from power/jitter, physical range checks; (2) bibliographic verification of
every title against Crossref (title similarity >= 0.75), checking year and
venue; (3) title-embedded metric check where the title itself states jitter
or power. Metric values inside papers cannot be verified without full
texts; this report verifies existence, year, venue, and internal/metric
consistency, and flags the rest for spot-checking.

## Results
- Internal consistency: 2 issues in 1,197 rows.
  - "A 21-GHz Fractional-N Synthesizer in 130-nm CMOS" (VLSI 2007):
    reference spur stored as +35.0 dBc (sign likely dropped; should be -35).
  - "Nonharmonic Injection-Locked PLLs..." (TCAS-I 2010): power stored as
    0.00096 mW (unit likely W->mW slip; plausibly 0.96 mW).
- Crossref: 1,120/1,197 titles found (93.6%); year matches within +/-1 for
  1,082; venue string matches for 973 (remainder mostly venue naming
  variants). 38 entries match a Crossref record without a year field
  (pre-2006 records); container names confirm the stated venue/year.
- Real year mismatches (>1 year): 9 (listed below).
- Not found in Crossref: 77 (listed below; mostly ISSCC/ESSCIRC
  digest entries and very recent papers — absence from Crossref is not
  evidence the paper does not exist).
- Title-metric check: jitter stated in title vs database, 150 checked,
  15 differ by >25% (mostly title best-case vs table operating point; a few
  likely transcription errors). Power stated in title vs database, 102
  checked, 19 differ by >25% (includes mW/GHz and sub-block power in
  titles; clear errors include 22.06 mW stored as 2.06 and 0.9 mW stored
  as 9.0).

## Real year mismatches
- A 0.5-V 1.9-GHz low-power phase-locked loop in 0.18-μm CMOS | DB 2007 VLSI | Crossref 2016 Microwave and Optical Technology Letters
- A Low-Jitter Open-Loop All-Digital Clock Generator with 2 Cycle Lock-Time | DB 2007 CICC | Crossref 2009 IEEE Transactions on Very Large Scale Integration 
- A 3.2GHz Digital Phase-Locked Loop with Background Supply-Noise Cancellation | DB 2016 ISSCC | Crossref 2021 2021 International Symposium on VLSI Design, Autom
- Low power FSK transceiver using ADPLL with direct modulation and integrated SPDT for BLE a | DB 2016 A-SSCC | Crossref 2018 2018 23rd Asia and South Pacific Design Automation
- A 2.5–5.6 GHz Subharmonically Injection-Locked All-Digital PLL With Dual-Edge Complementar | DB 2018 TCAS-I | Crossref 2015 ESSCIRC Conference 2015 - 41st European Solid-Stat
- A 77-GHz Mixed-Mode FMCW Generator Based on a Vernier TDC With Dual Rising-Edge Fractional | DB 2020 TCAS-I | Crossref 2018 2018 IEEE Asian Solid-State Circuits Conference (A
- A Second-Order Purely VCO-Based CT  ADC Using a Modified DPLL Structure in 40-nm CMOS | DB 2020 JSSC | Crossref 2018 2018 IEEE Asian Solid-State Circuits Conference (A
- A 0.003-mm2 440fsRMS-Jitter and -64dBc-Reference-Spur Ring-VCO-Based Type-I PLL Using a Cu | DB 2021 TCAS-I | Crossref 2019 2019 IEEE Asian Solid-State Circuits Conference (A
- A 79.3fsrms Jitter Fractional-N Digital PLL Based on a DTC Chopping Technique | DB 2024 VLSI | Crossref 2026 IEEE Journal of Solid-State Circuits

## Not found in Crossref
- VLSI 2005 | 4.0GHz 0.18/spl mu/m CMOS PLL based on an interpolate oscillator
- RFIC 2006 | A dual-band four-mode /spl Delta/-/spl Sigma/ frequency synthesizer
- TCAS-I 2008 | A Fully Integrated Spread-Spectrum Clock Generator by Using Direct VCO Modulation
- VLSI 2009 | A 320fs-RMS-jitter and 300kHz-BW all-digital fractional-N PLL with self-corrected TDC and fast tempe
- VLSI 2009 | A 5GHz phase-locked loop using dynamic phase-error compensation technique for fast settling in 0.18-
- VLSI 2009 | A bandwidth tracking technique for a 65nm CMOS digital phase-locked loop
- VLSI 2009 | A compact 0.8–6GHz fractional-N PLL with binary-weighted D/A differentiator and offset-frequency Δ−Σ
- VLSI 2009 | A low-voltage, 9-GHz, 0.13-μm CMOS frequency synthesizer with a fractional phase-rotating and freque
- A-SSCC 2010 | A 58–63.6GHz quadrature PLL frequency synthesizer in 65nm CMOS
- TCAS-II 2011 | A 0.5/0.8-V 9-GHz Frequency Synthesizer With Doubling Generation in 0.13- μm CMOS
- VLSI 2011 | A 3.6GHz 1MHz-bandwidth ΔΣ fractional-N PLL with a quantization-noise shifting architecture in 0.18µ
- TCAS-I 2011 | A Continuously Tunable Hybrid LC-VCO PLL With Mixed-Mode Dual-Path Control and Bi-level Modulated Co
- JSSC 2011 | A Distributed Oscillator Based All-Digital PLL With a 32-Phase Embedded Phase-to-Digital Converter
- TCAS-II 2011 | A High-Performance PLL With a Low-Power Active Switched-Capacitor Loop Filter
- VLSI 2011 | A low spur fractional-N digital PLL for 802.11 a/b/g/n/ac with 0.19 psrms jitter
- A-SSCC 2012 | A 0.38 mm2, 10mhz-6.6 GHz quadrature frequency synthesizer using fractional-N injection-locked techn
- JSSC 2012 | A 2 GHz fractional-N digital PLL with 1b noise shaping ΔΣ TDC
- ISCAS 2012 | A low-power fast-settling bond-wire frequency synthesizer with a dynamic-bandwidth scheme
- ISSCC 2012 | An All-Digital Clock Generator Using a Fractionally Injection-Locked Oscillator in 65nm CMOS
- ISSCC 2013 | 20.1 A 2.5-to-3.3GHz CMOS Class-D VCO
- ESSCIRC 2013 | A 0.3-to-8.5GHz frequency synthesizer based on digital period synthesis
- VLSI 2013 | A 12GHz 210fs 6mW digital PLL with sub-sampling binary phase detector and voltage-time modulated DCO
- VLSI 2013 | A 25GHz 100ns lock time digital LC PLL with an 8-phase output clock
- VLSI 2013 | A 288fs RMS jitter versatile 8–12.4GHz wide-band Fractional-N synthesizer for SONET and SerDes commu
- RFIC 2013 | A sub-1mw 5.5-GHz PLL with digitally-calibrated ILFD and linearized varactor for low supply voltage 
- VLSI 2013 | An 8.5 mW, 0.07 mm2 ADPLL in 28 nm CMOS with sub-ps resolution TDC and < 230 fs RMS jitter
- TCAS-I 2013 | Performance Analysis of Energy-Efficient BBPLL-Based Sensor-to-Digital Converters
- ISSCC 2014 | 15.1 A 0.0066mm2 780μW Fully Synthesizable PLL with a Current-Output DAC and an Interpolative Phase-
- ISSCC 2014 | 15.4 A 20-to-1000MHz ±14ps Peak-to-Peak Jitter Reconfigurable Multi-Output All-Digital Clock Generat
- TCAS-II 2014 | A 0.4-V, 90 ∼ 350-MHz PLL With an Active Loop-Filter Charge Pump
- RFIC 2014 | A 0.6/1.2-V 14.1-mW 96.8GHz-to-108.5GHz transformer-based PLL with embedded phase shifter in 65-nm C
- VLSI 2014 | A 4.4–5.4GHz digital fractional-N PLL using ΔΣ frequency-to-digital converter
- CICC 2014 | An 8GHz first-order frequency synthesizer based on phase interpolation and quadrature frequency dete
- ISSCC 2015 | 10.8 A Wideband Fractional-N Ring PLL Using a Near-Ground Pre-Distorted Switched-Capacitor Loop Filt
- ISCAS 2015 | A 24GHz low power and low phase noise PLL frequency synthesizer with constant KVCO for 60GHz wireles
- ISSCC 2015 | A 5GHz -95dBc-Reference-Spur 9.5mW Digital Fractional-N PLL Using Reference-Multiplied Time-to-Digit
- TCAS-I 2015 | A Fixed-Frequency Quasi- Hysteretic Buck Converter With PLL-Based Two-Stage Adaptive Window Control
- ESSCIRC 2016 | A 2 GHz 3.0 mW type-I digital ring-based PLL
- TVLSI 2016 | A Top–Down Design Methodology Encompassing Components Variations Due to Wide-Range Operation in Freq
- ISSCC 2017 | 19.5 A 2.4GHz RF Fractional-N Synthesizer with 0.25fREF BW
- JSSC 2017 | A 0.23-μg Bias Instability and 1-μg/√Hz Acceleration Noise Density Silicon Oscillating Accelerometer
- CICC 2017 | A 0.8~1.3 GHz Multi-phase Injection-locked PLL 
Using Capacitive Coupled Multi-ring Oscillator 
with
- JSSC 2017 | A 2.4-GHz ZigBee Transmitter Using a Function-Reuse Class-F DCO-PA and an ADPLL Achieving 22.6% (14.
- ISSCC 2017 | A 2.5-to-5.75GHz 5mW 0.3psrms -Jitter Cascaded Ring-Based Digital Injection-Locked Clock Multiplier 
- TCAS-I 2017 | A Temperature Compensated Triple-Path PLL With KVCO Non-Linearity Desensitization Capable of Operati
- A-SSCC 2017 | A −245 dB FOM 48 fs rms jitter semi-digital PLL with intrinsic temperature compensation in 130 nm CM
- CICC 2018 | A -236.3dB FoM Sub-Sampling Low-Jitter Supply-Robust Ring-Oscillator PLL for Clocking Applications w
- CICC 2018 | A 1.2 ps-Jitter Fully-Synthesizable Fully-Calibrated Fractional-N Injection-Locked PLL Using True Ar
- JSSC 2018 | A Type-I Sub-Sampling PLL With a 100 × 100 μm2 Footprint and −255-dB FOM
- JSSC 2019 | A 320-fs RMS Jitter and −75-dBc Reference-Spur Ring-DCO-Based Digital PLL Using an Optimal-Threshold
- RFIC 2019 | A 9.6 mW Low-Noise Millimeter-Wave Sub-Sampling PLL with a Divider-less Sub-Sampling Lock Detector i
- ISSCC 2019 | Digital Leakage Compensation for a Low-Power and LowJitter 0.5-to-5GHz PLL in 10nm FinFET CMOS Techn
- TCAS-I 2019 | Numerical Jitter Minimization for PLL-Based FMCW Radar Systems
- ISSCC 2020 | 25.5 A Self-Calibrated 1.2-to-3.8GHz 0.0052mm2 Synthesized Fractional-N MDLL Using a 2b Time-Period 
- A-SSCC 2020 | A 0.4-1.7GHz Wide Range Fractional-N PLL Using a Transition-Detection DAC for Jitter Reduction
- TMTT 2020 | A 32-Step Phase-Compensated Spread-Spectrum RF-PLL With 19.44-dB EMI Reduction and 10-fs Extra RMS J
- TCAS-II 2020 | A U-Band PLL Using Implicit Distributed Resonators for Sub-THz Wireless Transceivers in 40 nm CMOS
- JSSC 2020 | Analysis of a 28 nm CMOS Fast-Lock Bang-Bang Digitial PLL With 220 fs RMS Jitter for Millimeter-Wave
- ISSCC 2021 | 32.4 A 104fsrms-Jitter and −61dBc-Fractional Spur 15GHz Fractional-N Subsampling PLL Using a Voltage
- VLSI 2021 | A 19-GHz PLL with 20.3-fs Jitter
- JSSC 2021 | A Low-Jitter and Low-Reference-Spur Ring-VCO- Based Injection-Locked Clock Multiplier Using a Triple
- JSSC 2021 | A Reference-Waveform Oversampling Technique in a Fractional-N ADPLL
- JSSC 2021 | A Time Amplifier Assisted Frequency-to-Digital Converter Based Digital Fractional-N PLL
- CICC 2022 | A 2-GHz Dual-Path Sub-Sampling PLL with Ring VCO Phase Noise Suppression
- TCAS-I 2022 | A 529-μW Fractional-N All-Digital PLL Using TDC Gain Auto-Calibration and an Inverse-Class-F DCO in 
- JSSC 2023 | A 20-GHz PLL With 20.9-fs Random Jitter
- A-SSCC 2023 | A Low-Voltage Bias-Current-Free Pseudo-Differential Hybrid PLL Using a Time-Interleaving Flip-Flop P
- ESSCIRC 2024 | A 2.5mW Fully-Passive 2nd-Order Noise-Shaping Bang-Bang PLL with Adaptive DCO Gain Controller Achiev
- ISSCC 2024 | A 5.5us-Calibration-Time, Low-Jitter, and Compact-Area Fractional-N Digital PLL Using the Recursive-
- JSSC 2024 | Canceling Fundamental Fractional Spurs Due to Self-Interference in a Digital Phase-Locked Loop
- RFIC 2025 | A 13.5 to 23 GHz Compact PLL Based on a 0.006mm2 Transformer-Based Dual-Resonator Tuned LC VCO in 5n
- CICC 2025 | A 22.4-25.6GHz Ping-Pong Sub-Sampling PLL Featuring Unified Supply Voltage and Balanced 2nd Harmonic
- VLSI 2025 | A 55.8-to-64.2GHz, 58.3\textfs_\textrms -Jitter, -250.2\textdB-FoM_\mathrmJ Fractional-N Cascaded PL
- VLSI 2025 | A 6.4GHz Fractional-N PLL with 96.6fsrms Jitter and -257.4dB FoM
- ESSCIRC 2025 | A 7.7-to-9.8GHz SAR TDC FMCW ADPLL with −131dBFS Linearity for 111MHz/25.6us Chirp
- VLSI 2025 | A Fractional-N Digital-PLL Based on a Power-Gated Ring-Oscillator and a Frequency-Stabilizing Loop A
- ISSCC 2026 | A 14GHz Chopper-Refolding Sampling PLL Achieving 33.8\textfs_\textrms and 80.8dBc Reference Spur wit

## Corrections applied (2026-12-15, approved)
Applied via scripts/apply_corrections.py after the merge pipeline:
1. VLSI 2007 21-GHz fractional-N: ref_spur +35.0 -> -35.0 dBc
   (`spur_sign_corrected`).
2. ISSCC 2015 22.06-mW bang-bang DPLL: power 2.06 -> 22.06 mW
   (`power_title_corrected`), FoM -211.4 -> -201.1 dB.
3. ESSCIRC 2016 307-MHz PLL: jitter 190.5 fs -> 190,500 fs (190.5 ps)
   (`jitter_unit_corrected_ps_to_fs`), FoM -256.6 -> -196.6 dB.
4. A-SSCC 2019 crystal-less TX: power 96 -> 0.096 mW
   (`power_unit_corrected_uw_to_mw`, `power_scope_tx_total`).
5. JSSC 2015 530-ps CP-PLL: jitter/FoM blanked pending confirmation
   (`jitter_suspect_unit_slip_excluded`); stored 470 fs conflicted with the
   title's 530 ps.
Verified false alarms left unchanged: TCAS-I 2010 960-nW IL-PLL power and
TCAS-II 2015 9.0-mW total power. Headline operating-point differences
flagged `headline_point_differs` (ISSCC 2023 ULV-SS-PLL, 135-fs LO).
Paper headline statistics unchanged after corrections.

## Audit & ETH-EECIS Alignment Update (2026-12-25)

1. **Script Path Fixes**: Updated hardcoded `data/processed/` paths to `data/` across all 12 scripts in `scripts/` so the entire pipeline runs reproducibly from a fresh clone.
2. **CSV Structural Repair (`scripts/repair_csv.py`)**:
   - Repaired 2 column-shifted 35-field CSV rows:
     - `TMTT 2019` NTU 93.4–104.8 GHz Cascaded PLL (unquoted comma in `pn_raw`); populated verified authors (`Yi Xiang et al.`) and `oscillator = LC` (`csv_shift_repaired;web_verified_authors`).
     - `TVLSI 2022` Lianxi Liu 2.55 GHz CPPLL (extra comma before `title`); populated verified `oscillator = LC` (Class-C VCO), `ref_spur_dbc = -89.4`, and `f_ref_mhz = 40.0` (`csv_shift_repaired;web_verified_osc_refspur`).
   - Cleaned 76 titles of IEEE/LaTeX markup artifacts (`/spl mu/`, `\textfs_\textrms`, `\mathbffs`, `$\Delta\Sigma$`, `_x0002_`, etc.).
   - Flagged 5 non-clock-PLL entries (`non_pll_excluded`, never deleted): 2012 QPLL-timed bandpass ADC, 2020 VCO-based sensor readout, 2020 PAM4 CDR, 2020 purely VCO-based CT ADC, and 2021 adaptive digital CDR.
3. **Lossless 3-CSV ETH-EECIS Merge (`scripts/merge_eth_survey.py`)**:
   - Merged `pll_data.csv` (228 matched & enriched), `pll_data_republished.csv` (17 matched backfills with conference venue folded into `venues_all`; no duplicates added), and `pll_data_uncategorized.csv` (1 matched backfill; kept `JSSC'26` pure injection-locked ring VCO separate).
   - Preserved exact `[ETH-type: PD-Arch]` tags (246 rows) and converted ETH `TuningPercent` (decimal ratio) to percentage (`%`).
4. **Deduplication, Deterministic Derivations & Web-Verified Backfill**:
   - Merged 6 exact normalized duplicate title pairs in `scripts/apply_corrections.py` (cleanly deleting 6 ghost SQLite rows), bringing the corpus to **1,195 PLL designs** (1,151 clean; 90 VCO rows unchanged).
   - Verified `VLSI 2025` Rossoni ("Power-Gated Ring-Oscillator") stays `oscillator = LC` per ETH full-text classification (72.2 fs @ 19.5 mW, −249.7 dB FoM).
   - Expanded `scripts/supplement_missing.py`: `tuning_range_pct` +392, `int_frac` +263, `pn_1mhz_dbc_hz` +204, `f_center_ghz` +119, `oscillator` +86, `ref_spur_dbc` +17, `process_nm` +3, `area_mm2` +3, `frac_spur_dbc` +1.
   - Added `data/verified_backfill_2020_2026.csv` cross-confirming `ISSCC 2025` D. Sun (79.53 mW, 65 nm), `TMTT 2025` (0.11 mm², 28 nm), `JSSC 2026` (0.09 mm², 7 nm), `CICC 2026` (28 nm, 10 k–100 MHz), and adding `TVLSI 2025` F. Bu (`area_mm2 = 0.14`, `oscillator = LC`).
5. **Updated Completeness (clean subset)**:
   - All clean PLLs (n=1,151): `process_nm` 85.4%, `power_mw` 80.3%, `f_center_ghz` 79.6%, `tuning_range_pct` 64.8%, `area_mm2` 60.7%, `jitter_fs` 53.9%, `int_frac` 53.3%, `fom_jp_db` 51.8%, `oscillator` 38.7%, `ref_spur_dbc` 26.2%, `frac_spur_dbc` 18.3%.
   - 2020–2026 clean PLLs (n=325): `process_nm` 95.7%, `f_center_ghz` 94.8%, `power_mw` 92.3%, `jitter_fs` 89.2%, `area_mm2` 87.7%, `fom_jp_db` 86.2%, `int_frac` 85.8%, `tuning_range_pct` 80.3%, `oscillator` 79.4%.
   - 2022–2026 clean PLLs (n=204): `jitter_fs` 99.0%, `f_center_ghz` 98.5%, `process_nm` 98.0%, `area_mm2` 96.6%, `power_mw` 96.1%, `fom_jp_db` 95.6%, `int_frac` 94.6%, `oscillator` 93.1%.
