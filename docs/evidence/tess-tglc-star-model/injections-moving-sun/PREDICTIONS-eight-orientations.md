# A false-alarm rate of 1 percent for the best-member follow-up

Recorded on 2027-01-01 UTC, before the cut was set and before any rank against eight orientations was computed on sector 73 data.

**Question.** The [best-member test](PREDICTIONS-best-member.md) leaves out the places where a member crosses the track of the best member. Those places hold high scores, so the noise that is left is too quiet, and pure noise passes the cut of 1 percent in 1.1 to 1.7 percent of cases, the more the larger the group. That is good enough to compare two models of the Sun and not to call a detection.
Can the rank be made to pass at most 1 percent at every group size, without losing real bodies?

## The change

The best score is ranked against the same group at other places, as before, and also against the group flipped in x, in y and in both, and transposed: eight orientations in all ([best_member_eight.py](best_member_eight.py)). A turned group has the same number of members and the same shape, and meets other noise. The places left out are then a small part of the whole.

- Each orientation has its own normalization, made as that of the first is.
- In every orientation a place is left out where a member shares more than a tenth of its bins with the best member's track, or where fewer members have a score than at the peak.
- **The cut comes from a simulation alone** ([noise_rank.py](noise_rank.py)): for each of four group sizes the largest cut, at most 0.01, that at most 1 percent of 20,000 noise trials pass. The smallest of the four is used for every peak.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| E1 | Control: the 128 reads of the 16 retained bodies give the scores and the one-orientation ranks of [control.json](best-member/control.json) | any difference; the run stops |
| E2 | The cut is at least 0.008 | a smaller cut |
| E3 | **Fresh null tracks:** of 2,000 on each chip, from unused seeds, the number that pass does not exceed 1 percent (one-sided binomial test, 5 percent) and its 95 percent upper limit is at most 2 percent | either fails on either chip |
| E4 | The same test holds for the larger half of the groups on each chip | it fails on a chip |
| E5 | Of the 64 bodies of each chip and arm at 1.0 e/s, at most 10 percent fewer pass than with one orientation at 0.01 | more are lost |
| E6 | No retained peak of sector 59 passes | one passes |

**E3 and E4 decide.** If both hold, the rank with this cut may be quoted as a false-alarm rate of 1 percent for one peak on these two chips. If either fails, the best-member test stays a comparison of models, and the cut is not tuned on the tracks that refuted it.

## What was seen before

- A trial of the simulation with another seed and 12,000 trials: one orientation passes 0.96, 1.05, 1.36 and 1.36 percent of noise over the four sizes, and eight pass 0.93, 0.86, 0.98 and 0.99 percent. E2 is therefore nearly known.
- With one orientation 1 of 1,000 null tracks passed on chip 4 and 12 of 1,000 on chip 3. These tracks are not used again.
- The one-orientation ranks of the 64 bodies and of the peaks are on record. Three of the eight reads of peaks have a member, and the smallest p is 0.034.

## Bounds

Null tracks of one chip fall on one image and share members, so they are not independent and the binomial limits are somewhat too narrow. A real peak is the largest of a search, and this rate is for one peak, not for the search.

## Amendment after the null tracks were read

Recorded on 2027-01-01 UTC after E1 to E6 were read and held, and before the new simulation was run. A reader found that the simulation drew square fields and groups up to 41 pixels wide, while on chip 4 a quarter of the groups are wider, up to 54 by 10, and a transposed group loses about two fifths of its places.

- **New simulation:** for each chip 40,000 trials in fields with the median count of places of the images, upright and transposed, and groups up to the widest on that chip. The rule for the cut stays.
- **The cut can only fall.** If the new simulation gives more than 0.0095, 0.0095 stays. E1 to E6 are then read again at the lower cut; a lower cut passes fewer null tracks by construction, so E3 and E4 are no new test, and the cost in bodies (E5) is what can fail.
- **Each orientation by itself:** the null tracks are read once more, with the same seeds, to record the places and the share that reaches the peak's score in each of the eight. If the transposed four met other noise than the upright four, these shares would part. Exploratory, without a limit.
- **Dependence:** tracks that meet the same noise peak are counted as one cluster, and that upper limit stands beside the binomial one.
