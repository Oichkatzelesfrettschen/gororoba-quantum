# Prediction: a forward-peak excess at the 30 au floor of the sector 19 camera 1 search

Status: prediction, committed before any count below is read. Phase P1 of the
[search limits inventory](search-limits-inventory.md): the cheapest look for moving bodies that the 30 au distance
floor (inventory row L01) cuts off. A body nearer than 30 au moves faster than every trial of the search, yet a body
at 20 to 30 au still partly stacks along the nearest fast trials, so it would raise the forward peak count of the
nearest shell, shell 1 (the 30 and 33 au nodes; `SHELL_FIRST` of [blind_search_ccd.py](blind_search_ccd.py)), and
leave the time-reversed passes untouched, since a reversed track never follows a real mover.

## Data

Retained tables only; no pixel is read and no GPU runs.

- Primary: CCD 3 under V4, [peaks-shells-forward.tsv.gz](blind-s19-ccd3/V4/peaks-shells-forward.tsv.gz) and
  [peaks-shells-reverse.tsv.gz](blind-s19-ccd3/V4/peaks-shells-reverse.tsv.gz) (200 peaks per core and shell, snr,
  robust and plain statistics), shell thresholds [thresholds.tsv](blind-s19-ccd3/V4/thresholds.tsv).
- The V2k30, V4k3 and V4k10 tables of the same CCD repeat the count; they share the pixels, so together with V4 they
  count as one line of evidence and are reported beside it, not combined with it.
- Secondary: CCD 4 stage 3, [peaks-forward.tsv.gz](blind-s19-ccd-stage3/peaks-forward.tsv.gz) and
  [peaks-reverse.tsv.gz](blind-s19-ccd-stage3/peaks-reverse.tsv.gz), which keep 200 peaks per core and statistic
  across all nodes; a core whose 200th snr peak lies at or above the band floor below is truncated, and its count is
  a lower bound, reported as such.
- Catalogued bodies: the known-bodies tables of each CCD ([CCD 3](blind-s19-ccd3/known-bodies.tsv),
  [CCD 4](blind-s19-ccd/known-bodies.tsv)) give each body's pixel at t0.

## Method

- Statistic: snr rows only.
- Band: a peak counts in shell s when its snr lies at or above B_s = R_s - 1, where R_s is the variant's shell
  threshold (the band reaches below the threshold, where the reversed passes hold enough peaks to measure a
  difference; the peaks at or above R_s were already admitted and vetted).
- Exclusion: a peak within 5 px of a catalogued body's t0 pixel, in the same CCD, is dropped from both directions.
- Per shell s: forward count F_s, reversed count V_s, excess E_s = F_s - V_s, scale sigma_s = sqrt(F_s + V_s).
- Control: shells 2 to 4 carry whatever general forward excess the pipeline has; the test compares shell 1 with
  them: Z = E_1 / sigma_1 - mean over s = 2 to 4 of E_s / sigma_s.
- CCD 4 stage 3 has no per-shell tables: its peaks are binned by node into the same shells through their
  `delta_au`, with R_s replaced by the stage 3 overall threshold of [admit-summary.txt](blind-s19-ccd-stage3/admit-summary.txt).

## Predictions

- P1-1 (no floor-edge excess): on CCD 3 V4, Z lies below 3. Against it: Z at or above 3, which makes every
  non-catalogued shell 1 forward peak in the band a vetting target and moves the 15 au floor run (inventory phase
  P2) ahead of the other phases.
- P1-2 (agreement): the three other CCD 3 variants give Z of the same sign as V4. Against it: a sign change, which
  marks the excess as a background-model effect rather than sky signal.
- P1-3 (CCD 4): the CCD 4 stage 3 Z, from the untruncated cores, lies below 3; a truncated core is reported and
  enters no conclusion.

## Limits

The band counts peaks, not bodies, and one body can raise several peaks in a shell; a body far below 30 au whose
fastest stacking trial falls under B_1 leaves no trace here (phase P2 tests that range directly). The catalogued
exclusion uses the t0 pixel and misses a body whose stacking trial peaks more than 5 px from it.
