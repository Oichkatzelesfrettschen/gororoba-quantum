# Results: V4 blind search of sector 19 camera 1 CCD 4

The V4 background finds on CCD 4 the three known bodies that V2k30 finds, and no other peak stands above its
threshold. With these tables the [known-body gate](known-body-gate/RESULT.md) reads blind finds for all 18 scored usable
bodies of CCDs 3 and 4 on both sides; its verdict stays undecided. Predictions:
[PREDICTIONS-blind-s19-ccd4-v4.md](PREDICTIONS-blind-s19-ccd4-v4.md). Tables: [blind-s19-ccd4/V4/](blind-s19-ccd4/V4/).

## Run

Forward and reversed passes of all 64 cores, 2026-12-25T13:43:34Z to 15:19:36Z at commit f68aba11d on an RTX 4070 Ti,
1,599 s of card time, no core failed:

    "$PYTHON" -B -W error blind_search_ccd.py search3 BINNED OUT forward,reverse I J --ccd 4 --variant V4
    "$PYTHON" -B -W error blind_search_ccd.py admit3 BINNED OUT blind-s19-ccd4/V4 --ccd 4 --variant V4

Settings are the engine's own for `--variant V4`: window residual with side medians of 3 days, column median, box
median of 15 by 15 px, Huber clip on the per-bin score images, the snr statistic against 24 null tracks pooled over
50 px, 200 peaks a core, threshold at the largest reversed snr of the CCD. The one intended difference from the CCD 3
passes is `--ccd 4`, which selects the CCD 4 data and its null-track seed.

Engine: the CCD 3 V4 tables were made at 453611dec. A replay of CCD 3 core 0,0, forward, at f68aba11d returns peak
tables identical byte for byte (measured, one core and one pass).

## Threshold

R = 7.268 (reversed, core 5,2, column 1373, row 728, 64.3 au); the next reversed values are 7.159, 6.987, 6.857 and
6.630. Shell thresholds: 6.376, 6.575, 7.268, 7.162 ([thresholds.tsv](blind-s19-ccd4/V4/thresholds.tsv)). CCD 4 under
V2k30: 7.013.

## The ten usable bodies

Peak is the largest forward snr within 2 px among the 200 kept peaks of the body's core. Forced is the V4 score of
[scores-ccd4-V4.npz](known-body-gate/scores-ccd4-V4.npz).

| Body | V4 blind | Peak | px | au | Forced | V2k30 blind |
|---|---|---|---|---|---|---|
| 84922 (2003 VS2) | found | 12.625 | 0.33 | 48.3 | 12.66 | found |
| (2010 WD81) | found | 11.150 | 0.25 | 53.1 | 11.11 | found |
| 19521 Chaos (1998 WH24) | found | 10.188 | 0.32 | 43.9 | 9.87 | found |
| 757460 (2003 UP292) | not found | 6.146, below R | 0.62 | 33.0 | 5.97 | not found |
| (2010 VE253) | not found | none within 5 px | | | 3.34 | not found |
| 143991 (2003 YO179) | not found | none within 5 px | | | 3.14 | not found |
| (1998 WS31) | not found | none within 5 px | | | 2.33 | not found |
| (2004 TE282) | not found | none within 2 px (4.93 at 4.2 px) | | | 0.82 | not found |
| (2004 TX357) | not found | none within 5 px | | | 0.32 | not found |
| (2018 RW137) | not found | 5.249, below R | 0.59 | 48.3 | 4.55 | not found |

The three found bodies are the only forward peaks above R ([admission.tsv](blind-s19-ccd4/V4/admission.tsv)); each
passes the two-orbit vetting, and no reversed peak exceeds any of them. Unidentified peaks above R: 0. (2018 RW137), usable by
the MPC orbit covariance ([known-body-gate/RESULT.md](known-body-gate/RESULT.md)), had no class when the predictions
were written: P3 counts the six other bodies.

## Predictions

| Prediction | Outcome |
|---|---|
| P1: R in 6.5 to 8.5 | 7.268: held |
| P2: 84922, Chaos and 2010 WD81 found | all found: held |
| P3: none of the other six found | none: held |
| P4: 0 to 6 peaks above R away from catalogued bodies | 0: held |
| P5: 2,000 to 4,000 card seconds a pass | missed: about 800 s a pass (1,599 s for both) |

P5 took its estimate from the CCD 3 passes on the earlier engine (about 2,700 s each).

## Limits

- No grid7 injection pass ran on CCD 4 under V4, so its completeness there is unmeasured.
- The CCD 4 work directory is a rebuild with 190 bins
  ([known-body-gate/RESULT.md](known-body-gate/RESULT.md), limits of the CCD 4 scores).
- The engine replay covers one core and one pass of CCD 3.
