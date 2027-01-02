# Injections drawn from a moving-Sun model

The cross-sector searches and their injections both hold the Sun at rest. Here the same 16 bodies per set move as an n-body model with the giant planets moves them, and the unchanged searches look for them.

**On CCD 3 the family follows the moving bodies to a third of a pixel, and the joint score shows no large drop, so by the rule set beforehand the cross-sector read is not repeated.** A small loss near the detection threshold is not excluded. The answer rests on I3 and I4;
the counts of passes hold as well, but they could hardly have failed. **On CCD 4 a new follow-up that can pass excludes a loss of 25 percent at 1.0 e/s for bodies spread evenly over the family, so that read is not repeated either** ([below](#ccd-4-with-a-test-that-can-pass)). The retained follow-up in sector 73 could not tell: as the search reads it, 15 or 16 of the 16 bodies cannot pass at any flux. Once the Sun moves, one orbit at the edge of the CCD 3 box has no member within 2 pixels, and one at the near side of the CCD 4 box has none within 1 pixel, the radius of that search. From the peak that the search itself measures, 41 percent of such bodies pass both sectors with the Sun at rest and 37 with it moving ([below](#the-whole-chain-from-a-measured-peak)).

[PREDICTIONS.md](PREDICTIONS.md) fixed the rules in `cc1db4dc8`, with three amendments. 

| Set | Verdict |
|---|---|
| CCD 3 | passes: I0 to I4 hold. I5, also a deciding prediction, fails because the twin with the Sun at rest is missed too; by the rule that opens no repeat |
| CCD 4 | passes with the best-member test, at 1.0 e/s. The first test did not decide it: I0, I1 and I6 to I8 hold, but I8 could not fail and I6 does not test the model error |

Records: [ccd3.json](ccd3.json), [ccd4.json](ccd4.json), [verdicts.json](verdicts.json).

| Id | Found | Holds |
|---|---|---|
| I0, control | every retained row returns: joint score, p and members nearby on CCD 3; score, pass flag and place in sector 59 and score and single p in sector 73 on CCD 4. The run started only after the families matched their retained sha256 ([check](family-sha256.txt)) | yes |
| I1, false alarms | 0 of 16 in every arm and set | yes |
| I2, CCD 3 at 2.5 e/s | 16 of 16 pass with the Sun at rest and 16 with it moving | yes |
| I3, joint score | median paired change 0.19 | yes |
| I4, nearest member | at most 0.34 pixel away; distance at most 0.27 percent further off, median 0.16 percent outward | yes |
| I5, edge body | the moving body does not pass, and **neither does its twin** (p = 0.13) | **no** |
| I6, CCD 4, sector 59 at 0.72 e/s | 11 and 13 of 16; median 5.59 and 5.70 | yes |
| I7, sector 73 at the member of the same state | median 2.98 falls to 0.86 on chip 4 and 2.64 to 1.10 on chip 3 | yes |
| I8, sector 73 as the search reads | 0 and 0 of 16 on chip 4, 1 and 1 on chip 3 | yes, but it could not fail |
| I9, edge body | no member within 2 pixels for the moving body; 0.78 pixel for its twin, where under 0.6 was predicted | **no** |

## Reading

- **The model error is real, and the family absorbs it.** The two models part by 2.3 to 2.9 pixels in sector 73. Read at the member with the body's own state, 8 and 5 of 16 bodies pass with the Sun at rest and none with it moving (I7).
  A neighboring member with a slightly larger distance follows the moving body to a third of a pixel (I4).
- **I8 could not fail.** The search multiplies the least p of the members near a peak by their number, and 1,000 null tracks bound a single p at about 0.001. A body with more than 10 members nearby cannot reach 0.01 at any flux. The medians are 136 on chip 4 and 65
  on chip 3 with the Sun at rest, 118 and 66 with it moving; one body per chip lies below 10, and on chip 4 it has none left once the Sun moves. The [retained record](../blind-s19-candidate-cross-sector-results.md) states this floor, and the prediction overlooked it. A test needs about 25,000 null tracks or a comparison of scores. The best scores, a reading not
  predicted: median 3.55 and 3.45 on chip 4, with the body that has no member counted as 0, and 2.97 and 4.02 on chip 3.
- **I2 and I6 say little about the model error.** At 2.5 e/s the weakest body of I2 scores 8.8 where 6.1 is enough. In sector 59 the moving Sun shifts a track by up to 1.6 pixels and bends it by 0.05 ([track-checks.json](track-checks.json)). The search is blind to a shift of the whole track, so I6 compares two places in the image.
- **I3 and I4 could have failed.** The limit of I3, 0.5, is 6 percent of what the planted flux adds to the median score (8.2), and the standard error of the median change is about 0.34. A true drop of 12 percent would fail it in about 9 of 10 tries; a drop of a few percent would not. No pass lost in 16 leaves up to 17 percent open at 95 percent.
- **The edge bodies show a hole and not its size.** On CCD 4 the body at the near side of the box (31.5 au) falls from 2 members to none on chip 4. On CCD 3, with the moving Sun no member of the family comes within 2 pixels, so the search is blind to it at any flux. Its twin has 7 members nearby and p = 0.13 at 2.5 e/s, so the box is thin there under
  both models, and the test does not isolate the model error. In an even sample of the CCD 3 box none of 1,809 orbits is missed by 0.5 pixel ([propagator models](../propagator-models/RESULT.md)).

Exploratory: at the fluxes between the predicted ones CCD 3 loses 1 of 1 pass at 0.68 e/s, 2 of 2 at 0.91 and 2 of 15 at 1.5, in four bodies, and gains none. That is weak evidence for a loss near the threshold: four changes in one direction have a chance of 1 in 16, or 1 in 8 for either direction. Against it, the paired change of the score has a positive median
at each of these fluxes (0.02, 0.12, 0.20) and 9 of 16 bodies rise. A body moved by 2.5 pixels lies on other noise, and those that pass first are the ones with lucky noise at the first place.
Check: more bodies at 1.0 to 1.5 e/s with the same noise under both tracks.

## Conditions of the test

- CCD 4 plants the 16 bodies of a set in one copy of the images, as the retained injections do; CCD 3 plants each in its own. PREDICTIONS.md says the latter of both. CCD 4 has three sets of 16, one per image.
- In sector 73 of CCD 4 a body with no member within 1 pixel counts as missed. The search would take the nearest member instead.
- Light time is left out in both arms. Less its mean in sector 19 it moves a body by at most 0.03 pixel; the Sun of the n-body model, which carries the inner planets, by 0.014, under the bound of 0.02 that the propagator page gives for 36 au. Both arms use one pixel map, equal to that of the search within 1.5e-5 pixel. All from [track_checks.py](track_checks.py), on 32 bodies per image.
- The code changed after the records: the paths run on the worker pool, types were corrected, and the scorer of the predictions handles a set without any member. Under the final code CCD 4 returns its whole record, and CCD 3 equal rows for three of its bodies at 0.91 and 2.5 e/s in both arms.

## What was seen before the last run

CCD 4 was first run on a substitute orbit family, since the table of TESS positions behind the retained one was lost. That run failed its control and decides nothing ([record](ccd4-substitute-family.json)), but its counts were read, at 01:40 UTC on 2026-12-31, so I6 to
I8 are not blind on CCD 4. The rule of I6 was last changed before that, at 01:17 (`52119a79c`). The lost table has 673 rows and stays lost. A table of 649 rows kept from another run lies on the same hourly grid, and the family rebuilt from it matches the retained one byte for byte. The cause of the loss: `horizons_table` keeps a table by its name and not by its query, so a run can read one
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

## CCD 4 with a test that can pass

**At 1.0 e/s the moving Sun costs this new follow-up less than 25 percent of bodies spread evenly over the family: the upper limit of the loss is 12.5 percent on chip 3 (one-sided, 95 percent) and 3.3 percent on chip 4 (97.5 percent).** Chip 4 needed a second look, whose rule was set after the first and before its bodies. The test ranks the largest score of the members near a peak against the same group of members moved to 18,900 to 40,700 other places
([predictions](PREDICTIONS-best-member.md), [script](best_member_follow_up.py), [scorer](best_member_score.py), [records](best-member)).

| Id | Found | Holds |
|---|---|---|
| B0, control | the retained rows of the 16 bodies return | yes |
| B1, false alarms | 1 of 1,000 null tracks on chip 4, 12 of 1,000 on chip 3 where at most 10 were predicted; the binomial chance of 12 or more is 0.30, so the test is not rejected | chip 4 yes, chip 3 **no** |
| B2, no flux | 0 of 64 on each chip | yes |
| B3, deciding flux | 1.0 e/s on both chips: 37 of 64 pass with the Sun at rest | yes |
| B4, first look | chip 3: 37 and 40 of 64 pass, loss -5 percent, upper limit 12.5. Chip 4: 37 and 30 of 64, loss 11 percent, upper limit 26.6 | chip 3 passes, chip 4 undecided |
| B5, mutant | read at the member of the same state alone, 70 and 81 percent are lost | yes |
| B6, retained peaks | none passes. Five of the eight reads have no member to score; the other three have p 0.034, 0.22 and 0.32, two of them at the nearest member, which lies farther than 1 pixel. The numbers of members are those of the [retained follow-up](../blind-s19-candidate-cross-sector-results.md), so the five say nothing about a body | yes |
| C1, second look at chip 4 | 189 new bodies: 33 lost, 45 gained, loss -6 percent, upper limit 3.3 at 97.5 percent | **passes** |
| C2, mutant | 74 percent are lost | yes |
| C3, share that passes at rest | 53 percent, inside 45 to 71 | yes |

- **Why the loss stays small:** the member with the body's own state loses it, as B5 and C2 show, and another member takes its place: with the Sun moving every body that passes, 40 on chip 3, 30 and 113 on chip 4, has its best score at a member other than its own. A body that moves by 2 to 3 pixels also lies on other noise, so many bodies change in both directions and only the difference counts.
- **Two looks:** the second look was written down after the first and before its bodies were planted, with stricter limits, and the first 64 bodies do not count in it. Together the two looks could pass a set with a true loss of 25 percent in up to 7.4 percent of cases (1 - 0.95 x 0.975), more than the 5 of one look; the limit found lies more than 6 standard errors from 25 percent. All 253 bodies of chip 4 together give a loss of -2 percent and an upper limit of 6.5. A rule for bodies that share a best member was added at 03:06 UTC, while the job waited for the card: its 2,339 s ended at 05:04, so no body was planted yet; no two share one.
- **Bounds:** the verdict holds at 1.0 e/s. At 0.72 e/s, with the Sun at rest and moving, 12 and 12 of 64 pass on chip 4 and 17 and 16 on chip 3, and of the 16 bodies of the first record 3 and 2, and 5 and 7; that is too few to bound a loss. It holds for bodies spread evenly over the family; the hole at the near side of the box (I9) stays. It says nothing about a peak that sector 59 missed, and it picks the members by the true path in sector 59 and not by a measured peak, so an error of the peak's place is outside it.
- **The 1 percent is not exact:** places where a member crosses the track of the best member are left out, and with them the copies of its own noise peak. In pure noise the share of false passes grows with the group, from 1.0 percent for a small one to 2.0 for the widest of chip 4 ([simulation](noise_rank.py), 40,000 trials, error 0.07). The next section gives a rank made for detections. On the images it is 1.2 percent on chip 3 and 0.1 on chip 4, where 10 of 1,000 would be expected and the second lowest p is 0.012: some places there score above nearly every null track, which makes the test strict on that chip. What they are is open. Both arms share this. For every cut of p from 0.001 to 0.05 the two limits that carry the verdict stay under 25 percent: at most 24.5 on chip 3, at 0.001, and 11.2 in the second look, at 0.0013. The first look at chip 4 alone goes up to 40. This check was made after the result; the scorer prints it.
- **Which code made which record:** control.json and false-alarms.json at `8bfdc4e21`, peaks.json and power.json at `c57443259`, more.json at `296aec828`. Between the first two only the search for the members near a retained peak changed, from one array to blocks.

Replay: `python best_member_score.py best-member` gives every row of the table from the records.

## A rank for detections, with a nominal rate of 1 percent

**Ranked against eight orientations of the member group at a cut of 0.0082, the follow-up passes 7 of 2,000 fresh null tracks on chip 4 and 11 of 1,998 on chip 3, 0.35 and 0.55 percent, and it finds 142 of 256 planted bodies, where the first rank finds 144.** The one-sided 95 percent upper limits are 0.66 and 1.13 percent when tracks that meet the same noise peak count as one, and 0.66 and 0.91 for independent tracks. So no excess over 1 percent is seen on either chip; on chip 3 a true rate slightly over 1 percent stays possible, and the limits hold for the one image of each chip.

Flipped in x, in y or in both, and transposed, a group keeps its members and its shape and meets other noise, so the places lost beside the best member become a small part of the null. The median count of places is 212,900 on chip 4 and 150,300 on chip 3, where the first rank has 33,600 and 19,500
([predictions](PREDICTIONS-eight-orientations.md), [script](best_member_eight.py), [scorer](best_member_eight_score.py), [records](best-member/eight)).

**The cut comes from simulated noise alone** ([noise_rank.py](noise_rank.py)): 40,000 trials for each chip, with its count of places and its sizes of groups. The smallest of the largest cuts that at most 1 percent of the trials pass is used for every peak.

| Chip, rows by columns of the group | First rank at 0.01, percent of noise that passes | Eight orientations at 0.01 | Largest cut for 1 percent |
|---|---|---|---|
| 4, 1 by 3 | 1.04 | 0.99 | 0.0100 |
| 4, 5 by 24 | 1.22 | 1.08 | 0.0091 |
| 4, 9 by 41 | 1.56 | 1.20 | **0.0082** |
| 4, 10 by 54 | 1.96 | 1.18 | 0.0086 |
| 3, 1 by 3 | 1.09 | 1.09 | 0.0093 |
| 3, 3 by 10 | 1.17 | 1.08 | 0.0092 |
| 3, 5 by 15 | 1.31 | 1.08 | 0.0092 |

| Id | Found at the cut of 0.0082 | Holds |
|---|---|---|
| E1, control | all 128 reads give the earlier scores and one-orientation ranks | yes |
| E2, the cut is at least 0.008 | 0.0082 | yes |
| E3, fresh null tracks | 7 of 2,000 and 11 of 1,998; at 1 percent 20 are expected | yes |
| E4, the larger half of the groups | chip 4: 0 of 978 over the median extent, 1 of 1,001 with its ties; chip 3: 4 of 829 and 6 of 1,020 | yes |
| E5, bodies at 1.0 e/s | Sun at rest 37 for 37 of 64 on chip 4, 36 for 37 on chip 3; moving 29 for 30 and 40 for 40 | yes |
| E6, retained peaks | none passes; the three with a member have p 0.036, 0.21 and 0.32 | yes |

- **Order:** rule in `2166d1a5b`, a first cut of 0.0095 in `5856badc4`, then the tracks. At that cut all six predictions held, with 11 and 11 passes and 145 bodies. Readers then found that the first simulation drew smaller groups and squarer fields than chip 4 has. The amendment in `16ae29501` allowed the cut only to fall, and the simulation that followed gave 0.0082. E3 and E4 at the lower cut are therefore no new test; its price is three bodies.
- **What may be quoted:** a nominal false-alarm rate of 1 percent for one peak on these two chips, at the cut of 0.0082, with the limits above. A search tests many peaks, and its own rate is larger. The members are picked by the true path in sector 59 and not by a measured peak.
- **Shared noise peaks:** on chip 3, 4 of the 11 passes meet one peak of the image. Every other dependence of tracks on one image is outside the limits, which only more images could measure.
- **Each orientation by itself:** the null tracks were read a second time to record the places and the share that reaches the score in each of the eight. For tracks with a score of 3.5 or more the upright four reach it at 4.1 percent of their places and the transposed four at 3.4 on chip 4, and at 1.7 and 1.0 on chip 3 ([turn_tails.py](turn_tails.py)). In simulated noise a gap as wide comes up in 52 and 9 percent of images, so the two halves are neither shown to differ nor shown to agree. That simulation, as the one for the cut, draws separate noise for each orientation, where on the sky all eight meet one image. On chip 3 the transposed four alone would pass 18 tracks and the upright four 5.
- **On the images the first rank would do as well, and the choice between the two is open.** At its own cut of 0.01 it passes 13 of the 2,000 tracks of chip 4 and 14 of the 1,998 of chip 3, upper limits 1.03 and 1.28 percent with tracks on one noise peak counted as one (1.03 and 1.09 for independent tracks). In the larger halves it passes 0 of 978 and 7 of 829, with ties 1 of 1,001 and 9 of 1,020. The excess that the simulation gives it, up to 2.0 percent, does not show there. What speaks for the eight orientations is the simulation alone.
- **One image is one draw of the high tail.** In simulated noise the share of places over the threshold that 1 percent of them pass varies from image to image by 75 percent of itself on chip 4 and 54 on chip 3, since an image holds few independent peaks that high. So 2,000 tracks on one image cannot fix the rate of that chip much better than that, whatever their number. The low count of chip 4 with the first rank, 1 of 1,000 tracks and then 13 of 2,000 where at least 20 would be expected, and p that are not uniform on either chip, can come from that.
- **Edge:** an upright member whose middle lies outside the image is left out, a turned one is not, and a place with more scored members than the peak stays in the null. This touches 83 of the 1,998 tracks of chip 3 and raises their p; none of them passes.

The control, the peaks and the bodies come from `e9a59072c`, which stacks the tracks of a group from shared partial sums; the null tracks were read again at `16ae29501` to record each orientation, with equal ranks.

## The rank on sixteen further images of each chip

**At the cut of 0.0082 the rank passes 0.72 percent of 16,000 null tracks on chip 4 and 0.81 percent of 15,988 on chip 3, so by the rule set beforehand it serves detections.** With the image as the unit the rule's one-sided 97.5 percent upper limits are 1.02 and 1.12 percent. One image of chip 4 passes 2.5 percent, and there a limit that makes some allowance for such a skew is 1.21. Sixteen images are too few for either limit to miss only the nominal 2.5 percent of the time ([below](#the-rank-on-sixteen-further-images-of-each-chip)). The rate to quote is the mean with the larger limit, and on chip 4 a true rate of 1.2 percent or somewhat more is not excluded
([predictions](PREDICTIONS-more-images.md), [script](more_images.py), [record](best-member/more-images.json)).

| Percent of null tracks that pass, mean and limits over 16 images | Chip 4 | Chip 3 |
|---|---|---|
| Eight orientations at 0.0082, all tracks | 0.72 (0.41 to 1.02) | 0.81 (0.51 to 1.12) |
| The same, tracks over the median extent | 0.47 (0.21 to 0.74) | 0.73 (0.36 to 1.11) |
| First rank at 0.01, all tracks | 0.98 (0.68 to 1.27) | 1.18 (0.83 to 1.52) |
| The same, tracks over the median extent | 0.73 (0.39 to 1.06) | 1.12 (0.72 to 1.53) |
| Upper limits of the eight orientations for skewed shares, all and wide tracks | 1.21, 0.82 | 1.12, 1.20 |
| Single images, eight orientations | 0.1 to 2.5 | 0.0 to 1.5 |

| Id | Found | Holds |
|---|---|---|
| F0, the fetch | both held fields return with their recorded sha256; four fields that TESScut had sent have the sha256 of their S3 versions ([checks](best-member/more-images-checks.json)) | yes |
| F1, the reading | before the run the score, both ranks and the count of places of all 4,000 recorded null tracks returned exactly, and with the last form of the reader every field does ([checks](best-member/more-images-checks.json)) | yes |
| F2, F3, F4 | lower limits, means and wide groups as in the table | yes, on both chips |
| F5, first rank | reported without a limit | |
| F6, chip 4 | the first rank passes 0.98 percent, so the 1 of 1,000 on the held image was the image | yes |

- **Extension:** over the first eight images chip 4 passed 0.75 percent and chip 3 0.88. Both lie in the band of 0.75 to 1.25, so the next eight were read for both chips, once, and the verdict comes from all sixteen. The limits make no allowance for this second look.
- **Skewed shares:** the limits of the rule are those of a t distribution, which the sixteen shares of chip 4 do not follow (skewness 1.9, or 2.1 with the correction for a small sample). The limits for skewed shares come from a studentized bootstrap with 100,000 resamples of the images. They were added after the first review and decide nothing: the rule asks for the means and the lower limits. In samples of sixteen with a known mean, drawn from the shares of chip 4 or from a gamma or lognormal distribution of their mean and spread, the bootstrap limit lies under that mean in 3 to 7 percent of cases and the t limit in 7 to 11, where 2.5 is nominal; with the spread of chip 3 it is 0.4 to 5 and 2 to 8 (`more_images.py coverage best-member/more-images.json`).
- **Images differ:** one image of chip 4 passes 2.5 percent and one 0.1. The rate holds for a track on an image drawn from the chip, not for every image. The shares have a standard deviation of 0.57 points on both chips, 79 percent of the mean on chip 4 and 71 on chip 3. In simulated noise the share of places over a fixed threshold varies by 75 and 54 percent of itself, so the rank does not make images more alike.
- **Columns of the held field:** the held fields lie at the left edge of chip 4 and the right edge of chip 3. The three further fields of chip 4 whose columns overlap those of the held one pass 1.43 percent on average and the other thirteen 0.55; on chip 3 two overlap, 35 columns short of the edge, and pass 1.35, and the other fourteen 0.74. With so few fields this is a lead and no measurement, and the rate at the place of the held fields can be larger than the mean.
- **Extent:** the longer side of the box around a group, in pixels. The prediction does not define it, and [best_member_eight_score.py](best_member_eight_score.py) takes the area of that box. By area the wide tracks pass 0.49 percent (0.21 to 0.77) on chip 4 and 0.81 (0.40 to 1.23) on chip 3, so F4 holds either way. These figures come from the full rows of the run, which are not kept; the record keeps the longer side alone.
- **First rank:** its mean on chip 3 is over 1 percent, and 1 percent lies between its limits on both chips, the upper ones being 1.27 and 1.52. The choice of the eight orientations now rests on the simulation and on a lower mean on both chips of the same tracks.
- **Scope:** camera 1 of sector 73, three-hour bins, groups of the held family, one peak at a time, with members picked by the true path. The sixteen fields of a chip share its detector and its scattered light, so they are not sixteen independent observations. Other sectors, cameras and bin lengths are not covered.

Replay: `python more_images.py score best-member/more-images.json` gives the table and the shares of single images. The null tracks came from `c9c0e27e3` on one NVIDIA RTX 4070 Ti.

## The whole chain from a measured peak

**A body of 1.0 e/s in both sectors passes the search of sector 59 and the rank in sector 73 in 41 percent of cases with the Sun at rest and in 37 with it moving. Over both chips, members from the measured peak in place of the true path cost 12.5 percent of the bodies and the moving Sun 5, with limits under the 25 percent that count. For chip 4 alone either loss could still reach 25.** All six predictions hold ([predictions](PREDICTIONS-search-chain.md), [script](search_chain.py), [scores](search_chain_score.py), records [bodies](best-member/chain/bodies.json) and [control](best-member/chain/control.json)).

| Of 128 spaced bodies | Sun at rest | Sun moving |
|---|---|---|
| Found in sector 59 | 121 | 123 |
| Found, and under the cut of 0.0082 at the true path | 69 | 68 |
| Found, and under the cut at the measured peak | 53 | 47 |
| The same on chips 4 and 3, of 64 each | 26 and 27 | 19 and 28 |

| Id | Found | Holds |
|---|---|---|
| S0, control | 32 reads of sector 59 return their scores, and all 256 reads at the true path their scores and ranks | yes |
| S1, found in sector 59 | 94.5 and 96.1 percent, for at least 80 | yes |
| S2, peak within 1 pixel of the true place | 99.2 percent in both arms, for at least 80 | yes |
| S3, price of a measured peak, Sun at rest | 12.5 percent, limits 4.9 and 20.1, for under 25 | yes |
| S4, price of the moving Sun in the whole chain | 4.7 percent, limits -5.9 and 15.2, for under 25 | yes |
| S5, near side, of 32 bodies | 13 pass with the Sun at rest and 10 with it moving | yes |

- **The chips by themselves,** read after the verdicts: the peak costs 17.2 percent on chip 4 (upper limit 29.4) and 7.8 on chip 3 (17.7); the moving Sun 10.9 on chip 4 (25.7) and -1.6 on chip 3 (14.3). With the Sun moving the peak costs 16.4 percent over both chips (24.6). The predictions pool the chips, and the earlier test did not, so this is a weaker statement than that one.
- **What a loss counts:** bodies lost less bodies gained. Of the bodies that pass at the true path the measured peak loses 23 of 69 with the Sun at rest and 29 of 68 with it moving; 7 and 8 others pass only there, by fewer and other members. The net number is the yield of a search, and no measure of the right orbit: none of the bodies gained passes by its own member. Without the gains the peak costs 18.0 percent of the 128 and the moving Sun 25.0, just at the bar. The reads at the true path count only for bodies found in sector 59, as the prediction says; with the seven others counted too the peak costs 15.6 percent (upper limit 23.5).
- **Where the bodies go:** sector 59 finds nearly all of them and places them well. Nearly half of those then fail the rank in sector 73 even at the true path, and the measured peak adds to that. The rank, and not the peak, is the larger loss at this flux.
- **Why the measured peak costs bodies,** read after the run: the track of the best member lies 1.2 pixels from the true one in the median at its farthest bin, and the rule takes the members within 1 pixel. A true path brings 91 and 84 members to the rank in the median and a measured peak 6 and 3. For 37 and 45 of the peaks no member is that near and the nearest one stands for them; of these, 13 and 11 pass, where 19 and 22 do at the true path. For 8 and 10 peaks no member reaches the chip in sector 73, and the body is lost.
- **A wider selection is the next test, on other bodies.** More members also give noise more chances, so the false-alarm rate of a wider rule has to be measured with it. The 1 pixel stays until then.
- **S5 rests on 3 bodies of 32** and could fall either way in a repeat. At the true path the order is the other one: 23 pass with the Sun at rest and 25 with it moving.
- **S1 and S2 could hardly fail:** sector 59 had found 11 and 13 of 16 bodies at 0.72 e/s. One peak of the 244 may be noise: it lies 1.9 pixels from its body, its track 6.1, and its rank is 0.86.
- **Scope:** one flux, equal in both sectors; one held image for each chip, planted again and again, so the bodies are no independent draws of the noise and the limits are too narrow by an unknown amount. The false-alarm rate at a measured peak is below.

The run took 2.3 hours on one NVIDIA RTX 4090 Laptop GPU beside other work.

### False alarms at a measured peak

**At the members of a measured peak the rank lets 0.84 percent of the noise pass on chip 4 and 0.76 on chip 3, near the 0.8 and 0.9 expected; the limits include the nominal 1.** The member groups of the measured peaks were moved at random over the sixteen further fields of each chip, which hold no planted body ([predictions](PREDICTIONS-chain-null.md), [script](chain_null.py), [record](best-member/chain/null.json)).

| Groups | Chip 4: reads, percent | Chip 3: reads, percent |
|---|---|---|
| All | 16,000: 0.84, limits 0.64 and 1.05 | 15,790: 0.76, limits 0.48 and 1.04 |
| One member | 5,932: 1.03, limits 0.74 and 1.31 | 6,576: 0.79, limits 0.41 and 1.17 |
| 2 to 10 members | 4,258: 0.80, limits 0.56 and 1.04 | 5,792: 0.66, limits 0.24 and 1.08 |
| More | 5,810: 0.68, limits 0.41 and 0.96 | 3,422: 0.84, limits 0.36 and 1.33 |

- **N0 to N3 hold on both chips.** N1 and N3 ask only that the lower limit is not over 1 percent, which a rate well over 1 could still meet. The upper limits say more, with the image as the unit: over all groups 1.05 and 1.04 percent, or 1.13 and 1.07 by the bootstrap that allows for skew. The run shows no excess over 1 percent; it does not show a rate under it. For a single member the skewed limits are 1.37 and 1.35.
- **Known answer.** Groups of more than ten members, which are like those of a true path, pass at 0.68 and 0.84 percent, where the earlier test found 0.72 and 0.81 for the latter.
- **Noise does not explain the bodies gained at the measured peak.** Of the bodies that sector 59 finds, 52 and 55 fail at the true path, and at this rate noise would pass 0.4 of them in each arm. The chain gained 7 and 8. In 13 of these 15 the score is lower than at the true path, in one equal and in one higher: they pass because the largest score of a few members is held to less than that of a hundred. Another track near the body holds enough of its light for that; it finds the body and not its orbit.
- **One peak, one test.** A search ranks every peak of sector 59, and its number of false alarms grows with them. That number is not measured here.
- **Time:** 11 minutes on the same card.

