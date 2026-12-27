# Predictions: the CCD 4 core 6,7 peak near 80 au in ground-based ZTF images

Written before any ZTF image of this field was fetched. The peak at raw (1629, 1859) of sector 19 camera 1 CCD 4 reads 6.628 with a 15 by 15 background box at 77.8 au, 7.463 at 9 by 9 and 7.752 at 7 by 7, both at 85.6 au ([box-size record](background-box-size/RESULT.md)). It stands 0.053
above the reversed maximum at one of three sizes, no catalog names it, and that record calls it no detection. Code: [blind_s19_ccd3_ztf_stack.py](blind_s19_ccd3_ztf_stack.py), field `far`.

## Test

The stack, the 80 offset cells, the 81 reversed cells, the injected bodies and the five tests are those of the [CCD 4 core 0,7 record](PREDICTIONS-blind-s19-ccd4-ztf-stack.md). Three things differ.

- **Track.** The trial track is that of the 15 by 15 peak (77.812 au, velocity 2.220953e-3 east and -1.269116e-3 north au/day), the only one whose velocity is retained. The place at BTJD 1828.6 is RA 87.946, Dec +39.792.
- **Family.** Trial distances run from 45 to 130 au by 0.4. The bound orbits that follow the track lie between 77 and 99 au (513 refits).
- **Seed.** 64846, value 7 of `docs/evidence/anu_qrng/draw-2026-12-26T190001Z.json`.

## What a body would look like

Its TESS flux on the fixed track is 2.19e-6, against 1.10e-6 for the body of core 0,7, which ZTF reads at r = 22.04. A real source would then have r near 21.3, or as faint as 21.9 if the choice of the largest peak raised the flux by three quarters. At 80 au that is an object more than
1,000 km across.

## Predictions

| Item | Prediction | What counts against it |
|---|---|---|
| F-1 (power) | at least 58 of 64 injected bodies at r = 21.4 and 45 of 64 at r = 21.8 exceed the largest offset cell | fewer |
| F-2 (the peak) | noise: the home cell stays at or below the largest offset cell | the discovery standard, or a follow-up target |

F-2 rests on three things: a reversed peak as high arises on about one CCD in five, the speed lies near escape, and a body of this brightness at this distance would be among the largest known. The same kind of argument was wrong for both earlier peaks.

## Amendment: the track of the smaller boxes

The file carries the time 2026-12-27T05:08:15Z, which git does not prove. The first image arrived at 05:08:44Z and the commit (30d73564f) followed at 05:08:45Z, so by the record the amendment comes one second after the first image, and that commit's sentence "before any ZTF image of this field was fetched" is wrong by its own time. No map was made and nothing was scored before it. The rule on two looks below was rewritten after a review, with the maps made and no cell scored. The record above calls the 15 by 15 track the only one whose velocity is retained. The search outputs behind the box-size record hold the other: at 9 by 9 and 7 by 7 the peak stands at 85.594 au with velocity 0 east and
-6.980137e-4 north au/day. The two tracks lie 28 arcsec apart 12 days from the middle of the sector and 113 arcsec apart at the ends of the 100 days, and every path of the first family stays 100 arcsec or more from most of the second, so the test above cannot see a body on the second track.

- **Second field.** `far7` runs the same stack on that track: 98 paths between 72 and 97 au, seed 62124, value 9 of the same draw.
- **Two looks.** The two fields are two looks at one peak and share images, so each pays for both: a home cell must exceed the larger of the two largest offset cells and the larger of the two largest reversed cells, with a tail probability in its own field at or below 0.0005, half of the 0.001 of the single test. The families are of like size:
  513 refits of which 71 paths differ, and 567 of which 98 differ. F-1 is counted against the same larger bar. Both home cells stay withheld until the nulls and injections of both are committed.
- **Prediction.** Noise on both tracks. That one place gives two tracks this far apart at two settings is itself what noise does and a body does not.

## Amendment: the weight of a night

Written after the null cells of `far` were read once and before either home cell. That read gives a median of 40.54 and a largest value of 58.91 over the 80 offset cells, and 38.94 and 61.30 over the reversed ones, against 9.02 on the CCD 4 body's field: noise there is not what the weights say. One night, BTJD 1812.87, holds 166 of the 264 images,
taken in 3.1 hours, and 88 percent of the weight. S over that night's map has a spread of 5.45 where the other nights have 1.07. Hypothesis: the images subtract one reference image, whose noise repeats in each and does not fall with their number.

- **Change.** The numerator and the weight of each night are divided by the square of the spread of S over its map (the middle 90 percent of values), where that exceeds 1. It applies to both fields, to the nulls, the reversed cells and the injected bodies alike.
- **Seen before the change.** The null cells above and the home cell of the reversed control (41.42). The home cells of `far` and `far7` were withheld, and `far7` had no map.
- **Tried and dropped.** A mask on places bright on other nights blanked 34 percent of the map and left the outliers; a cut on the spread of single images removed none.
