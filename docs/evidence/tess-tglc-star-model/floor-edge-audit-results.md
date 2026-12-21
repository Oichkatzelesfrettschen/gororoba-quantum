# Results: no forward-peak excess at the 30 au floor

Record: [PREDICTIONS-floor-edge-audit.md](PREDICTIONS-floor-edge-audit.md), committed at 062dd2d40 before any count
was read. Run: [floor_edge_audit.py](floor_edge_audit.py) on the retained tables at 4660bfff9 of main (the tables are
unchanged since their own records), output
[floor-edge-audit/counts.tsv](floor-edge-audit/counts.tsv) (sha256 prefix 65fad1e1beb3386e, byte-identical on a
rerun). Exploratory in no step: every rule is the record's.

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
- P1-2 holds: the other three variants give Z of the same sign (-0.07, -1.34, -1.68).
- P1-3 holds: CCD 4 stage 3 gives Z = -0.61 with no truncated core.

## Reading

The retained peaks show no population of partly stacking bodies just inside the 30 au floor at the band's depth, one
unit of snr below each shell's threshold. The test is blind to a body whose best trial in shell 1 falls below that
band, which includes most bodies well inside 20 au (inventory row L01); the 15 au floor run of inventory phase P2
remains the direct test of that range. The V4k10 shells 2 and 3 show the largest single-shell excesses (2.3 and 2.25
sigma), outside the record's test and with Z negative; they are a note for the phase P2 and P4 runs, not a finding.
