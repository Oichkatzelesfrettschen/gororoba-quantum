# Predictions: V4 blind search of sector 19 camera 1 CCD 4

Written 2026-12-25T13:43:34Z in a session record, before the first search pass of CCD 4 under the V4 background (the
first card hold starts at 13:43:59Z). The record was filed here after the run, so the time is the record's own stamp
and not a commit time. The sha256 6397abc33e2164974ff86b4981f50c0733b3fc48ce7da0fdae4187d629074d91 identifies the
scratch record as written before the run; the filed text adds its heading and rewords the record, so the digest does
not match this file and the order of writing is not checkable from the repository.

Read before writing: the retained forced scores of the usable CCD 4 bodies under V4
([known-body-gate/RESULT.md](known-body-gate/RESULT.md)), the thresholds of CCD 3 under V4 (7.167) and of CCD 4 under
V2k30 (7.013), and the times of the CCD 3 passes. The predictions are informed by them.

| Prediction | Counts against it |
|---|---|
| P1: the CCD-wide threshold (largest reversed snr over 64 cores) lies in 6.5 to 8.5 | a value outside the range |
| P2: 84922 (2003 VS2), 19521 Chaos and (2010 WD81) are each found: a forward peak strictly above the threshold within 2 px | any of the three not found |
| P3: none of (1998 WS31), (2004 TE282), (2004 TX357), 143991 (2003 YO179), (2010 VE253), 757460 (2003 UP292) is found | any of the six found |
| P4: forward peaks above the threshold farther than 2 px from every body of [bodies.tsv](known-body-gate/bodies.tsv) and of the CCD 4 census number 0 to 6 | 7 or more |
| P5: card time per pass, 2,000 to 4,000 s over 64 cores | a sum outside the range |

A run that ends before 64 cores leaves P1 to P5 open: a threshold over fewer cores is a lower bound.
Null tracks: `NULL_TRACK_SEED`, the engine's constant for CCD 4. The run draws no new seed.
