# Predictions: planted bodies through the whole CCD 4 chain

Recorded on 2027-01-02 UTC, before any body was searched at 1.0 e/s in sector 59 and before any sector 73 read at a measured peak.

## Why

The follow-up of [RESULT.md](RESULT.md) picks the sector 73 members by the true path of a body in sector 59. A search knows only its peak: a whole pixel and one best member out of 1.9 million. [search_chain.py](search_chain.py) plants each body in both sectors, lets the unchanged search find it, and reads sector 73 at the members of the measured peak.

## Method

- **Bodies:** the 64 spaced bodies of each chip whose reads at the true path stand in [bodies.json](best-member/eight/bodies.json), and 16 more a chip, evenly spaced in rank among the nearest 2 percent of the family, for the near side of the box. Flux 1.0 e/s in both sectors, the Sun at rest and moving.
- **Sector 59:** several bodies share one copy of the images, and in no bin do two of a copy lie within 12 pixels of each other. The peak of a body is the local maximum above the retained threshold of 5.0046 nearest its true place, at most 2 pixels away in x and in y. A body without one is missed.
- **Sector 73:** each body alone in its own copy. The members within 1 pixel of the track of the peak, or the nearest one where there is none, are ranked against eight orientations at the cut of 0.0082.
- **A body passes the chain** when it has a peak and its rank is at most the cut.
- **Loss** between two readings of the same bodies: (lost - gained)/n, with the one-sided 95 percent limits of [PREDICTIONS-best-member.md](PREDICTIONS-best-member.md). The loss that counts is 25 percent.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| S0 | Control: the 16 retained bodies of sector 59 return their scores within 0.001, at 0 and 0.72 e/s; all 256 reads at the true path return the score of bodies.json within 1e-4 and its rank within 2e-4 | any row off; the run then decides nothing |
| S1 | Sector 59 finds at least 80 percent of the 128 spaced bodies in each arm | fewer in either arm |
| S2 | The peak lies within 1 pixel of the true place, in x and in y, for at least 80 percent of the bodies found, in each arm | fewer |
| S3 | **The price of a measured peak:** with the Sun at rest, the chain costs less than 25 percent of the 128 bodies against the read at the true path of the bodies found in sector 59 | the upper limit is 25 percent or more: undecided if the loss is under 25, failed if it is over |
| S4 | **The moving Sun in the whole chain** costs less than 25 percent of the 128 bodies | as S3 |
| S5 | Near side: with the Sun moving, fewer of the 32 bodies pass the chain than with it at rest | as many or more |

S3 is the open one. The true path gives a body up to some hundred members, and the best member of a noisy peak can lie off the true track by more than the 1 pixel that selects its members; a peak that is one pixel off at the middle of sector 59 then points to other members in sector 73. A failure of S3 means that the search loses bodies between its two sectors and that the 1 pixel needs a wider value, to be fixed on other bodies.

## Amendment before the run

Recorded on 2027-01-02 UTC, after the paths of the bodies were read and before any was planted. The first rule dealt the 64 bodies out to four copies of 16. Two bodies of one copy would then lie 0.4 pixel apart, and each would add to the peak of the other. The rule of 12 pixels replaces it; the matched filter reaches 5 pixels. The retained injections of sector 59 kept 16 bodies in one copy, evenly spaced in the family, and their control here keeps that form.

The same reading gave the members within 1 pixel of each true path: of the 32 near-side bodies, 2 have none with the Sun moving, both on chip 3, and none lacks one with the Sun at rest. S5 was written before this was seen and stays.

## What was seen before

The reads at the true path are on record: with the Sun at rest 37 and 36 of 64 bodies pass on chips 4 and 3, moving 29 and 40. Sector 59 found 11 and 13 of 16 bodies at 0.72 e/s, with medians of 5.6 and 5.7. The three retained peaks with a member had only the nearest one in two cases. No score at 1.0 e/s in sector 59 has been seen.
