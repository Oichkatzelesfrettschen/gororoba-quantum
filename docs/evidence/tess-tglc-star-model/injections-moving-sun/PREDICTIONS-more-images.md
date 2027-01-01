# Null tracks on further images: predictions

Recorded before any image below is requested. The owner asked on 2027-01-01 for further images before the detection rank of [RESULT.md](RESULT.md) is used, since all null tracks of a chip so far share one image.

## Design

- **Images:** eight fields of sector 73 for each of CCD 4 and CCD 3 of camera 1, each of the size of the held field of that chip ([more_images.py](more_images.py), `places`). They are drawn without repeat from the grid of fields that do not overlap the held one, from a seed of the retained quantum draws. Same service, three-hour bins and normalization as the held fields.
- **Tracks:** 1,000 on each image, drawn as before, with the members of the held family at their places in the field. Both ranks come from one reading: eight orientations at the cut of 0.0082, and the first rank at 0.01.
- **Unit:** the image. The rate of a chip is the mean of the shares that pass, and its limits are one-sided 97.5 percent limits of a t distribution over the images.
- **Expected spread:** the recorded tracks meet 58 of the 120 squares of 24 pixels of the field of CCD 4 and 19 of 48 on CCD 3. White noise with such coverage gives shares around 0.65 to 0.85 percent for the eight orientations that vary between images by about 0.5 points. The limits of eight images then lie about 0.4 points from the mean, so the design rejects a mean over about 1.4 percent, and over about 1.3 with sixteen.
- **Extension:** if the mean of the eight orientations on a chip lies between 0.75 and 1.25 percent, the next eight fields of the same draw are read for both chips, once, and the verdict comes from all sixteen.

## Predictions

| Id | Prediction | What counts against it |
|---|---|---|
| F0, the fetch | the held field of CCD 3 through the fetch of this script equals the held bytes | any other value; no further field is fetched |
| F1, the reading | the first 100 recorded null tracks of each chip return on the held image | a score off by more than 1e-4 or a p by more than 2e-4; nothing is scored |
| F2, no excess | on each chip the lower limit of the rate of the eight orientations is at most 1 percent | a lower limit over 1 percent |
| F3, the rate | on each chip the mean rate of the eight orientations is at most 1 percent | a larger mean |
| F4, wide groups | F2 holds too over the tracks with an extent above the median of their chip | as F2 |
| F5, first rank | no limit is set; its rate and limits stand beside | |
| F6, chip 4 | the first rank passes at least 0.5 percent over the images of chip 4, so the 1 of 1,000 on the held image was the image | a smaller mean: chip 4 passes fewer for a lasting reason, which stays open |

## What each outcome does

- **F2, F3 and F4 hold on both chips:** the rank serves detections, and the page quotes its mean and its upper limit, not a rate under 1 percent unless that limit is.
- **F3 fails and F2 holds:** the rank is not used, and the owner gets the figures and the choice.
- **F2 or F4 fails on a chip:** the excess is shown, the cut of 0.0082 is withdrawn, and a new cut needs a prediction and images of its own.

An image on which fewer than 900 tracks have a score is reported, left out and not replaced, and so is a field that its tiles do not cover. With fewer than six images a chip has no verdict.

## Amendment of the fetch, 2027-01-01, before any null track of a further image was read

The fields come from the image cubes of MAST in its public S3 bucket and not from TESScut. F0 now covers both held fields: each must have the sha256 that its provenance records. Places, seeds, tracks, predictions and outcomes stay. Four fields had come through TESScut; they must equal the same fields from S3.

## Amendment of the reading, 2027-01-01, before any share was computed

[best_member_batched.py](best_member_batched.py) reads the tracks in place of best_member_eight.py. On 200 tracks of the first image of each chip it returns every field of the slower code without a difference, in 0.058 s a track for 0.78 on CCD 4 and 0.020 for 0.22 on CCD 3. F1 now covers all 4,000 recorded null tracks. The rows that the slower code had written were compared field by field and no share was formed from them. These rows hold the p of tracks of the first image, so this amendment rests on that statement and not on blindness; it changes no seed, place, cut or rule.

## Limits known beforehand

- Fields elsewhere on the chip stand in for the held one. The held fields lie at an edge of their chips, and stars, background and scattered light differ across a chip.
- The tracks of the family keep their shapes from the held place. A body elsewhere on the chip would move a little differently.
- The expected spread comes from white noise with a stand-in shape for the group, and not from the members.
- All images are of one sector, so nothing here speaks for another.
