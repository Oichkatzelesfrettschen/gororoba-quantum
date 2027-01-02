# Review of the seven later seasons of (2015 AB309), its lock to Neptune and the findings table

Change: gororoba-quantum pull request 1687, tier T3. Each finding was checked at its source before an edit.

| Reader | Head | Verdict |
|---|---|---|
| agy, gemini-4-neon-high | d19da7329 | fix first |
| andorra, Qwen 4 35B | 88c3cdfed | fix first |
| vibe, mistral-5-0-flash | 88c3cdfed | fix first |
| opencode, deepseek-v4.1-flash | 88c3cdfed | fix first |

The brief asked for the falsification of five or six claims: a body at the place in seven seasons, the order of prediction and read, the size of the place errors, the lock to Neptune, the findings table, and the statements on the count of places and on two recent results.

## Findings that stood

| Finding | Reader | Change |
|---|---|---|
| The middle of a season counted images that were not used | agy | weight of the images used; the orbit moves in its last digit |
| The swing was judged by gaps in the angle, and one side of each error alone was run | agy | the angle is followed through its turns; both sides, and ten errors |
| Six of 20 rows of the table misstate their record | agy | all 272 rows read again by two readers: 191 changed, 48 added; numbers must now stand within three lines |
| The two notes on recent results claim a use they do not have | agy, opencode | rewritten: neither gives a threshold or a speed here |
| The list of images ends on 2026-09-17, and the record said December | vibe | the archive was asked: it holds no later public image of the place |
| The excess scatter is uneven | andorra, vibe, opencode | four of seven seasons carry it; each group is named |
| Part of the excess is the reading itself, 1.10 to 1.23 on pure noise | opencode | stated |
| One filter alone does make the detection | vibe, opencode | red passes in seven seasons, green in six |
| Mixed offsets exceed the largest control in five seasons | opencode | stated |
| 3.1 errors at a factor of 1.8 does not follow without the plate term | andorra | the term is named |
| One table row calls a measured band unmeasured; one lags a later note of its record | andorra, opencode | corrected |
| 2.48 for 2.49; the rule for blank images misworded; a slow turn would pass for a swing | vibe, opencode | corrected, and the last stated as a limit |

| The hundredfold sharper axis was credited to the seven seasons | agy | the Subaru places give a factor of 74, the seasons 1.4 |
| The number check of the table matched parts of numbers | vibe | whole numbers are compared |
| No test covers the quarters and the mixed sums | opencode | a planted season is read both ways |
| Two cited results are missing from the table of sources | opencode | added, with what was read of each |
| The seven seasons carry errors too small, and the lock rests on them | agy, vibe, opencode | the orbit without them was run: locked in all 13 states |

While the last but five was checked, the author found that 20 of the 35 Pan-STARRS exposures of 2014 and 2015 had been planned before: the record had called all 35 unread.

## The hosted round, on 2f456a6e6

| Finding | Change |
|---|---|
| SZ-4 is judged by errors that the written rule does not name | stands: by the orbit's own errors 2024-25 misses by 3.55, and SZ-4 fails. The first part of SZ-3 was judged the same way: it holds by axis and not along the ellipse. Four readers and the author had passed both |
| A filter without images reads as a score of zero | stands: an unread box gives no number, the table counts the images of each filter, and a test holds both |
| The number check of the table ignores signs | stands: signs are compared and a flipped one fails the test. No row had a wrong sign |

## Findings that did not stand

| Finding | Reader | Evidence |
|---|---|---|
| The scatter is a defect of 2021-22 alone | agy | chi-square by quarter is 21 to 172 for 6 in four seasons |
| The first and last days are 2019-12-31 and 2026-12-31 | andorra | MJD 58849 is 2020-01-01 and MJD 61406 is 2027-01-01 |
| The order of push and fetch cannot be proved | agy | GitHub's log has the push at 23:20:40 UTC; the first image has 23:20:45 |
| The row on the four magnitudes of 2018 PO175 reverses their direction | opencode | the new values 23.04, 21.91, 21.63 and 21.22 are smaller than 23.15, 22.12, 21.82 and 21.39; the reader compared another column |
| A wrong track should be stacked | opencode | the 832 control boxes and 200 mixed sums a season are such tracks |

## Noted, without a change

- The Minor Planet Center's 22 lines, the index's 37 exposures and JPL's 32 observations are reads of live services on 2027-01-01. The record gives the date and no copy is kept (andorra, opencode).
- The table of nights counts those with a usable image, 35 in 2019-20, and the plan counts all, 36 (vibe).
- `home_score` gives zero where the score stage gives an empty value. A box without weight loses in both (vibe).
- The orbit takes 44 places before 2020, the 42 and two of the ZTF orbit; the record names them apart (opencode).

## Left open

Scores on science images or on another reference epoch, which would end the dependence on one set of references (andorra, vibe).

The cause of the excess scatter; a check of the cutouts' plates against Gaia; the release of January 2027. The resonance run takes 50 to 90 s and is no gate; its output is compared by `run --check` on request.
