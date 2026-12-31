# Injections drawn from a moving-Sun model

The cross-sector searches and their injections both hold the Sun at rest. Here the same 16 bodies per set move as an n-body model with the giant planets moves them, and the unchanged searches look for them.

**On CCD 3 the family follows the moving bodies to a third of a pixel, and the joint score does not drop, so the cross-sector read is not repeated.** The answer rests on I3 and I4. The counts of passes hold as well,
but they could hardly have failed. **For CCD 4 the follow-up in sector 73 gives no answer:** as the search reads it, 15 of 16 bodies cannot pass at any flux. An orbit at the edge of each box has no member near it once the Sun moves.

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
- **I8 could not fail.** The search multiplies the least p of the members near a peak by their number, and 1,000 null tracks bound a single p at about 0.001. A body with more than 10 members nearby cannot reach 0.01 at any flux, and the median is 136 on chip 4 and 65
  on chip 3; one body per chip lies below that. The [retained record](../blind-s19-candidate-cross-sector-results.md) states this floor, and the prediction overlooked it. A test needs about 25,000 null tracks or a comparison of scores. The best scores, a reading not
  predicted: median 3.55 and 3.50 on chip 4, 2.97 and 4.02 on chip 3.
- **I2 and I6 say little about the model error.** At 2.5 e/s the weakest body of I2 scores 8.8 where 6.1 is enough. In sector 59 the moving Sun bends a track by at most 0.05 pixel, and the search is blind to the shift of the whole track, so I6 compares two places in the image.
- **I3 and I4 could have failed.** The limit of I3 is 6 percent of the median signal, and the standard error of its median is about 0.34, so it excludes a loss of about 12 percent and not a small one. No pass lost in 16 leaves up to 17 percent open at 95 percent.
- **The edge bodies show a hole and not its size.** On CCD 4 the body at the near side of the box (31.5 au) falls from 2 members to none on chip 4. On CCD 3, with the moving Sun no member of the family comes within 2 pixels, so the search is blind to it at any flux. Its twin has 7 members nearby and p = 0.13 at 2.5 e/s, so the box is thin there under
  both models, and the test does not isolate the model error. In an even sample of the CCD 3 box none of 1,809 orbits is missed by 0.5 pixel ([propagator models](../propagator-models/RESULT.md)).

Exploratory: at the fluxes between the predicted ones CCD 3 loses 1 of 1 pass at 0.68 e/s, 2 of 2 at 0.91 and 2 of 15 at 1.5, in four bodies, and gains none. That is no evidence for a loss near the threshold. The paired change of the score has a positive median
at each of these fluxes (0.02, 0.12, 0.20), 9 of 16 bodies rise, and four changes in one direction have a two-sided chance of 1 in 8. A body moved by 2.5 pixels lies on other noise, and those that pass first are the ones with lucky noise at the first place.
Check: more bodies at 1.0 to 1.5 e/s with the same noise under both tracks.

## Conditions of the test

- CCD 4 plants the 16 bodies of a set in one copy of the images, as the retained injections do; CCD 3 plants each in its own. PREDICTIONS.md says the latter of both. CCD 4 has three sets of 16, one per image.
- In sector 73 of CCD 4 a body with no member within 1 pixel counts as missed. The search would take the nearest member instead.
- Light time is left out in both arms, and the Sun of the n-body model stands in for the Sun and the inner planets together. A reader measured 0.02 pixel at most for the first and 0.01 for the second.
- The code changed after the records: the paths run on the worker pool, and three types were corrected. RERUN_NOTE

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
