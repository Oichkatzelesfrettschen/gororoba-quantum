# Results: no forward-peak excess at the 30 au floor

Record: [PREDICTIONS-floor-edge-audit.md](PREDICTIONS-floor-edge-audit.md), committed at 062dd2d40 before any count
was read. Run: [floor_edge_audit.py](floor_edge_audit.py) on the retained tables at 4660bfff9 of main (the tables are
unchanged since their own records), output
[floor-edge-audit/counts.tsv](floor-edge-audit/counts.tsv) (sha256 prefix 65fad1e1beb3386e, byte-identical on a
rerun). Every rule of the table below is the record's.

| Table | Shell 1 F, V (E/sigma) | Shell 2 | Shell 3 | Shell 4 | Z |
|---|---|---|---|---|---|
| CCD 3 V4 | 430, 452 (-0.74) | 132, 126 (0.37) | 125, 151 (-1.57) | 33, 27 (0.78) | -0.60 |
| CCD 3 V2k30 | 1, 2 (-0.58) | 2, 3 (-0.45) | 3, 3 (0.00) | 5, 9 (-1.07) | -0.07 |
| CCD 3 V4k3 | 62, 82 (-1.67) | 155, 156 (-0.06) | 35, 39 (-0.47) | 2, 3 (-0.45) | -1.34 |
| CCD 3 V4k10 | 1, 1 (0.00) | 8, 1 (2.33) | 41, 23 (2.25) | 11, 9 (0.45) | -1.68 |
| CCD 4 stage 3 | 50, 53 (-0.30) | 17, 12 (0.93) | 2, 1 (0.58) | 1, 2 (-0.58) | -0.61 |

F and V are the forward and time-reversed snr peaks at or above R_s - 1 after dropping peaks within 5 px of a
catalogued body; no core's 200-peak list reaches the band floor in any table, so no count is truncated.

## Verdicts

- P1-1 holds: Z = -0.60 on CCD 3 V4, below 3. Shell 1 holds fewer forward than reversed peaks in the band.
- P1-2 holds: the other three variants give Z of the same sign (-0.07, -1.34, -1.68). The agreement carries little
  under V2k30 and V4k10, whose deeper thresholds leave 1 to 3 shell 1 peaks in the band, so their Z comes from the
  control shells (V4k10: +2.33, +2.25, +0.45); V4 and V4k3 carry the test.
- P1-3 holds: CCD 4 stage 3 gives Z = -0.61 with no truncated core.

## The inventory's falsifier in the band

The inventory names reversed counts above forward counts at the floor nodes as the sign that the reversed passes are
no null there. In the band, shell 1 holds at least as many reversed as forward peaks in every table: E/sigma of
-0.74 (V4), -0.58 (V2k30), -1.67 (V4k3), 0.00 (V4k10) and -0.30 (CCD 4 stage 3). Four of the five tables share the
CCD 3 pixels and count as one line of evidence; the reversed maximum sits in each band by construction and supplies up
to one of each excess; and every value lies within 1.7 sigma of zero by the record's own sigma, which overstates the
precision of clustered peaks. The reversed passes therefore show no detectable surplus over the forward ones at the
floor nodes, and no deficit either: the falsifier does not fire at the depth this test reaches.

## Reading

Two properties of the statistic bound how far the numbers read as z-scores. The reversed maximum R_s always lies in
the band, so V_s holds that peak by construction and E_s carries an offset of up to -1, which matters only in shells
of a few peaks. And sqrt(F_s + V_s) treats peaks as independent, while one source can raise several (core 5,0 holds
two V4 shell 1 peaks 4 px apart), so the true spread of E_s is wider and E_s/sigma_s and Z overstate their own
significance in either direction; the shell 1 values are negative, so neither property moves a verdict.


The retained peaks show no population of partly stacking bodies just inside the 30 au floor at the band's depth, one
unit of snr below each shell's threshold. How much of a 20 to 30 au body the shell 1 trials stack is not measured here: the band has no injection-calibrated
sensitivity, so the test bounds the excess the retained peaks show, not the population of bodies. The test is blind
to a body whose best trial in shell 1 falls below that band, which includes most bodies well inside 20 au (inventory row L01); the 15 au floor run of inventory phase P2
remains the direct test of that range. The V4k10 shells 2 and 3 show the largest single-shell excesses (2.3 and 2.25
sigma), outside the record's test and with Z negative; they are a note for the phase P2 and P4 runs, not a finding.

## The inventory's definition (exploratory)

This section follows the counts above and was not part of the record: the stage 2 statistic and the exchangeable
probability below were chosen after the first output, so it carries no verdict.

The P1 row of the [search limits inventory](search-limits-inventory.md), committed before this run, counts peaks at
or above each shell threshold rather than one unit below it, adds CCD 4 stage 2, and names as its falsifier reversed
counts that exceed forward counts at the floor nodes. The same script writes that count to
[floor-edge-audit/counts-at-threshold.tsv](floor-edge-audit/counts-at-threshold.tsv); CCD 4 stage 2 compares the
robust statistic, since its R is the largest reversed robust peak, and stage 3 the snr statistic.

- At R_s the reversed count is 1 in every CCD 3 shell by construction, because R_s is the largest reversed peak of
  the shell. Read literally, the inventory's falsifier fires: shell 1 holds 0 forward against 1 reversed under
  V2k30, V4k3 and V4k10, as do V4 shell 4 and V4k3 shells 3 and 4. It carries no evidence there, since reversed
  exceeds forward whenever no forward core reaches the largest reversed peak, which under exchangeable passes has
  chance 64/128 = 0.5 (computed); the record moved the band below R_s for that reason.
- Shell 1 forward peaks at or above R_1: 3 cores under V4 (5,0 twice at 1552, 85 and 1548, 86; 4,7; 0,1; margins
  0.09 to 0.15, listed in the [variants results](blind-s19-ccd3-variants-results.md#peaks-above-a-shell-threshold)),
  none under V2k30, V4k3 or V4k10, none in CCD 4 stage 2 (robust R = 13.309) and 1 in CCD 4 stage 3 against 1
  reversed.
- Under exchangeable forward and reversed passes, the chance that at least 3 of 64 forward per-core maxima exceed the
  largest of the 64 reversed ones is (64 x 63 x 62) / (128 x 127 x 126) = 0.12 (computed), so three V4 cores are no
  excess; across the four correlated variants shell 1 holds 3 cores against about 4 expected (one per variant).
- The inventory's acceptance sends each excess peak to vetting; no excess survives at threshold, and the three V4
  cores have no stamp vetting yet, which stays an open item of phase P1 beside the forced scores of the 27 in-grid
  catalogued bodies.
