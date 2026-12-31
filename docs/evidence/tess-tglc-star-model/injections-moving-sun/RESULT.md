# Injections drawn from a moving-Sun model

The cross-sector searches and their injections both hold the Sun at rest. Here the same 16 bodies per set move as an n-body model with the giant planets moves them, and the unchanged searches look for them.

**At the fluxes that the predictions name, the moving Sun costs no detection in either set, so the cross-sector read is not repeated.** Two limits go with that. The CCD 4 search finds almost nothing in
sector 73 at 0.72 e/s under either model, so its part of the answer is weak. And one orbit at the edge of the CCD 3 box disappears from the search altogether.

[PREDICTIONS.md](PREDICTIONS.md) fixed the rules in `cc1db4dc8`, with three amendments. Records: [ccd3.json](ccd3.json), [ccd4.json](ccd4.json), [verdicts.json](verdicts.json).

| Id | Found | Holds |
|---|---|---|
| I0, control | every retained row returns on both chips, on orbit families that match the retained sha256 | yes |
| I1, false alarms | 0 of 16 in every arm and set | yes |
| I2, CCD 3 at 2.5 e/s | 16 of 16 pass with the Sun at rest and 16 with it moving | yes |
| I3, joint score | median paired change 0.19 | yes |
| I4, nearest member | at most 0.33 pixel away; distance at most 0.27 percent further off, median 0.16 percent outward | yes |
| I5, edge body | the moving body does not pass, and **neither does its twin** (p = 0.13) | **no** |
| I6, CCD 4, sector 59 at 0.72 e/s | 11 and 13 of 16; median 5.59 and 5.70 | yes |
| I7, sector 73 at the member of the same state | median 2.98 falls to 0.86 on chip 4 and 2.64 to 1.10 on chip 3 | yes |
| I8, sector 73 as the search reads | 0 and 0 of 16 on chip 4, 1 and 1 on chip 3 | yes, but it could hardly fail |
| I9, edge body | no member within 2 pixels for the moving body; 0.78 pixel for its twin, where under 0.6 was predicted | **no** |

## Reading

- **The model error is real, and the family absorbs it.** The two models part by 2.3 to 2.9 pixels in sector 73. Read at the member with the body's own state, 8 and 5 of 16 bodies pass with the Sun at rest and none with it moving (I7).
  A neighboring member with a slightly larger distance follows the moving body to a third of a pixel (I4).
- **I8 has little power.** As the search reads sector 73 it takes the best of about 65 to 135 members, and the price of that choice leaves 0 and 1 passes of 16 even with the Sun at rest. A loss of 4, which would have
  failed I8, was not possible. For CCD 4 the evidence is sector 59, where the shift is small, and I4 on the other chip. An injection at a flux that sector 73 can recover would test it.
- **The edge body shows a hole and not its size.** With the moving Sun no member of the family comes within 2 pixels, so the search is blind to it at any flux. Its twin has 7 members nearby and p = 0.13 at 2.5 e/s, so the box is thin there under
  both models, and the test does not isolate the model error. In an even sample of the CCD 3 box none of 1,809 orbits is missed by 0.5 pixel ([propagator models](../propagator-models/RESULT.md)).

Exploratory: at the fluxes between the predicted ones CCD 3 loses 1 of 1 pass at 0.68 e/s, 2 of 2 at 0.91 and 2 of 15 at 1.5, in four bodies, and gains none, while the median score does not fall. `hypothesis:` near the threshold the
moving Sun costs a few percent of the passes. Check: more bodies at 0.9 to 1.5 e/s under a prediction of its own.

## What was seen before the last run

CCD 4 was first run on a substitute orbit family, since the table of TESS positions behind the retained one was lost. That run failed its control and decides nothing ([record](ccd4-substitute-family.json)), but its counts were read, so I6 to
I8 are not blind on CCD 4. The table was then found, and the family rebuilt from it matches the retained one byte for byte. The cause of the loss: `horizons_table` keeps a table by its name and not by its query, so a run can read one
that an earlier request left.

The first run of CCD 3 ended with an error at the edge body, which has no member nearby. The code then learned to score an empty list; its log had shown the scores of single bodies.

## Replay

```sh
D=docs/evidence/tess-tglc-star-model
"$PYTHON" $D/injections-moving-sun/nbody_injections.py ccd3 ROOT FAMILY --kernel de440s --out ccd3.json
"$PYTHON" $D/blind_s19_cross_data.py family ROOT BINNED   # with rebuilt-family-inputs/ in ROOT/_horizons
(cd ROOT && sha256sum -c large-files.sha256)
"$PYTHON" $D/injections-moving-sun/nbody_injections.py ccd4 ROOT BINNED --kernel de440s --out ccd4.json
"$PYTHON" $D/injections-moving-sun/score_predictions.py ccd3.json ccd4.json --out verdicts.json
```

The runs take 126 and 27 minutes on one laptop RTX 4090, and its host rebuilds the family in about 36.
