# Predictions: a follow-up of CCD 4 that can pass

Recorded on 2026-12-31 UTC, before any score of the new test was read. Only the geometry was looked at: members per body, places left for the null and run time.

## Why a new test

The sector 73 follow-up multiplies the least single p of the members near a peak by their number. 1,000 null tracks bound a single p at 0.001, so a peak with more than 10 members cannot pass at any flux, and the CCD 4 set of
[RESULT.md](RESULT.md) has no verdict. The script is [best_member_follow_up.py](best_member_follow_up.py).

## Method

- **Score:** the largest forced score over the members near the peak, on the images and the normalization of the retained follow-up.
- **Null:** the same largest score with all members moved together to every other place of the image. The number of members and their likeness enter both sides alike.
- **Places left out:** those where a member shares more than 10 percent of its bins, within 3 pixels, with the track of the best member; and those with fewer scored members than at the peak. A circle about the
  peak does not serve: the members of a body spread over up to 40 pixels along one direction, and a group moved along it lies on the body again. Between 19,000 and 40,000 places remain.
- **Pass:** p at most 0.01 over at least 200 places. A body without a member counts as missed.
- **Bodies:** 64 per chip, evenly spaced in the family, each planted alone in its own copy of the images, with the Sun at rest and with the Sun moving. The first and the last are also in the retained 16.
- **Deciding flux:** the least of 0.72, 1.0, 1.5 and 2.5 e/s at which at least 32 of 64 bodies pass with the Sun at rest. It is fixed from that arm alone, before the moving arm runs at it. Fewer passes than that could hide a loss.

## Predictions

| Id | Prediction | Counts against it |
|---|---|---|
| B0 | Control: for the retained 16 bodies the count of scored members equals the retained one and the best score agrees within 0.01, in both arms, at 0 and 0.72 e/s | any row off |
| B1 | False alarms: the 1,000 retained null tracks of each chip, each read as a peak with its own members, pass in at most 1 percent of the scored cases | more than 1 percent; the test itself is rejected where the excess has a binomial chance under 5 percent |
| B2 | No flux: at most 3 of the 64 bodies per chip pass | 4 or more |
| B3 | A deciding flux exists on each chip and is at most 1.5 e/s | none, or 2.5 |
| B4 | **Verdict:** the moving Sun costs less than 25 percent of the bodies at the deciding flux | see below |
| B5 | Mutant: read at the member of the same state alone, the moving Sun costs at least 25 percent | a smaller loss: the comparison cannot see the model error |
| B6 | No retained sector 59 peak passes | one passes |

B4 reads the bodies in pairs. With b bodies lost and c gained of n, the loss is (b - c)/n and its one-sided 95 percent limits lie 1.645 sqrt(b + c - (b - c)^2/n)/n + 1/n to either side.

- **Passes:** the upper limit is under 25 percent on each chip.
- **Fails:** on a chip the loss is at least 25 percent and the lower limit above 0. The cross-sector read of CCD 4 is then repeated with the barycentric model.
- **Undecided:** anything else.

A failed B0, a rejected test under B1 or a failed B5 leaves the set without a verdict. The share of 25 percent is the 4 of 16 of the first record. At 16 bodies a difference of 4 comes up by chance in about 1 of 10 cases near half recovery, so the number of bodies was raised to 64. The retained 16 at 0.72 e/s are reported beside it.

B1 and B2 differ from the wording set down earlier for this test, "at most 1 percent" and "none of the 16". Both are reported. A valid test exceeds 1 percent of 1,000 cases about half the time and passes one of 32 bodies by chance in about 1 of 4 runs, so neither rejects it alone.

The stages run in the order B0, B1, peaks, bodies. A failed B0 or a rejection under B1 ends the run before a planted body is ranked.

## What was seen before

For the retained 16 bodies the best scores are on record ([ccd4.json](ccd4.json)): medians at 0.72 e/s 3.55 at rest and 3.45 moving on chip 4, and 2.97 and 4.02 on chip 3. At the member of the same state 8 and 5 bodies passed at rest and none moving, so B5 is partly
known. For the peaks no single p under 0.040 is on record, so B6 is nearly known. No rank under the new null has been seen for any body or peak.

## Second look at chip 4

Recorded on 2027-01-01 UTC, after the result of the first 64 bodies and before any new body was planted.

The first look leaves B4 undecided: on chip 3 the upper limit of the loss is 12.5 percent, on chip 4 it is 26.6 percent, over the 25 percent of the rule. The loss on chip 4 is 7 of 64 bodies, with 31 bodies that change in one direction or the other, so more bodies can decide it.

- **Bodies:** 189 new ones on chip 4, three between each two neighbors of the first 64, planted and read in the same way at the deciding flux of 1.0 e/s, which stays fixed. The first 64 are not counted again.
- **Limits:** one-sided 97.5 percent (1.96 in place of 1.645), since this is the second look at the same question.
- **Chance to decide:** if the true loss is the 11 percent seen, the upper limit is expected near 21 percent.
- **No third look.** If this one is undecided, the record says so, and the cross-sector read of CCD 4 is repeated with the barycentric model, which removes the question.

| Id | Prediction | Counts against it |
|---|---|---|
| C1 | **Verdict of chip 4:** the upper limit of the loss is under 25 percent, and the set passes | passes: upper limit under 25 percent; fails: loss at least 25 percent with the lower limit above 0; undecided: anything else |
| C2 | Mutant: read at the member of the same state alone, the loss is at least 25 percent | a smaller loss: C1 then gives no verdict |
| C3 | With the Sun at rest 45 to 71 percent of the new bodies pass, as 58 percent of the first did | outside: the new bodies differ from the first |

CCD 4 passes when chip 3 passes the first look, as it does, and chip 4 passes C1.

Added on 2027-01-01 at 03:07 UTC, before the output of the second look was read: the paired limits take the bodies as independent. In the first look no two bodies of an arm share their best member. The new bodies lie closer together, so the count of bodies that share a best member with another body is reported for each arm;
where it is over 5 percent of the bodies in either arm, C1 gives no verdict.
