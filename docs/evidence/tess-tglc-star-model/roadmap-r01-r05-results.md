# Results: roadmap items R-01, R-02, R-04 and R-05

Record: [roadmap-r01-r05-verification.json](roadmap-r01-r05-verification.json), written by
`scripts/verify_tess_roadmap_r01_r05.py --out`; its `criteria` entry holds each registered criterion against the measured
number. Predictions: [PREDICTIONS-roadmap-r01-r05.md](PREDICTIONS-roadmap-r01-r05.md), committed on 2026-12-23. All
inputs are synthetic and deterministic; no TESS pixel enters.

| Prediction | Criterion | Measured | Outcome |
|---|---|---|---|
| P-R01 | core difference at most 1e-12, all 6,181 tracks | 3.7e-13 | holds |
| P-R01 | addition reduction at least 8.5 | 9.20 | holds |
| P-R01 | excursion at 1000 au above 0.15 px | 4.17 px | holds |
| P-R02 | retention at least 0.92 at 12 au | 0.998 | holds |
| P-R02 | gain over one sheet at least 0.08 at 12 au | 0.076 | fails |
| P-R04 | slabs 1 to 5 bit-identical, slab 6 finite, 500 admitted, zero misses | identical, finite, 2,605 admitted, 0 misses | holds for the main branch's model |
| P-R05 | trail agreement within 2e-3 at 4 px | 2.9e-3 (point fraction 3.8e-3) | fails |
| P-R05 | trailed over point gain at least 0.25 at 4 px | 0.135 | fails |
| P-R05 | fit RMS below 0.05 px, parallax error below 0.01 | both hold on both orbits | holds |

P-R02 and P-R05 are therefore rejected as registered.

- **Radial sheets.** The one-sheet bank keeps 0.927 of the co-moving S/N at 12 au, so five sheets can add at most 0.078
  there. At 15 au, the second registered control, the gain is 0.023. At 9 au, which carried no prediction, it is 0.160.
- **Trailed kernel.** The closed forms give a gain of 0.132 at 4 px and 0.469 at 7 px, so the registered 0.25 did not
  follow from them. The agreement limit fails because the closed forms integrate over the plane and the kernel is sampled
  at whole pixels. The point fraction divides by the sampled sum of squares, which at a width of 0.8 px exceeds the
  integral by 4 exp(-pi^2 0.8^2) = 7.2e-3 of its value; aliasing of the cross term offsets part, and 3.8e-3 remains. The
  trailed fraction divides by the root of that sum, whose excess is half as large, and differs by 2.9e-3.
- **Reflex motion at 1000 au.** Of the 4.17 px, all but 0.027 px is uniform motion, which a velocity track absorbs. The
  criterion therefore shows that the source moves, and does not show that its distance can be measured.

Departures from the registered text:

- The slab 6 model is the one of the main branch, which gives an infeasible probe zero radial velocity; the registered
  text anchors at an interior Halton point. That repair is not implemented, so P-R04 says nothing about it.
- The record's agreement criterion takes the larger of the trailed and the point difference; the registered text names
  the trailed one. Both exceed the limit.
- The recovery check reads the 49 core pixels of every track, because the full stacks of the 9 au bank would hold 1 TB.
- An earlier run used 64 bins, 96 of the 6,181 tracks and no case at 15 au, with a gain of 0.069 at 12 au. A review
  found the three departures; this record runs the registered inputs, and every outcome is the same.

The synthetic geometry stands in for the sector: the bank returns tangent-plane shifts (east, north), and no search reads
it yet.
