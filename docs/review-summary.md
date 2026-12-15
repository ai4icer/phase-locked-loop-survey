# Data review summary

- 41 flagged entries reviewed: 11 jitter values had been entered in
  picoseconds into a femtosecond column (FoM distorted by 60 dB); corrected
  with a quality flag after checking the original papers. One negative-power
  parse error removed. Nine pure DLLs flagged and excluded from performance
  plots. 29 simulated-only entries kept in the database, excluded from plots.
- Venue attribution spot-checked against originals; conference-to-journal
  extensions keep all venues in `venues_all`, statistics count the primary
  venue once.
- Missing values are NR and never imputed. Jitter integration bandwidth is
  stated for only ~5% of entries; FoM is recomputed uniformly from power and
  jitter and should be read as a diffusion metric, not a strict ranking.
