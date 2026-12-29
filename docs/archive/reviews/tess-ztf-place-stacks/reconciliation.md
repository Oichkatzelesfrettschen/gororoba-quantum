# Reconciliation: the stacks of the 97 places, before their target cells open

## First reader (agy, Gemini Neon high, on `2cb4aad25`)

| Finding | Disposition |
|---|---|
| Null cells of one place can follow another place's target; the record named one such pair of several | survives: five pairs, by a computation at the search epoch that corrects the reader's offsets ((108, 68) arcsec for CCD 3 places 8 and 54, not (218, -58)); cells within 60 arcsec leave the pool |
| `open` did not enforce the record's rules on unlike places, and did not check the code | survives: it stops or skips, and wants the code committed |
| A target grid of half-width 36 rounds the weight's first index otherwise than the whole search | survives, and is the best finding of the round: now 40; a card test shows the fault at an odd cut and its absence at an even one |
| Masks at other scales, tilings, or over a whole image are missed | survives for the whole image; refuted for the rest: of 3,851 cutouts, 3,848 carry a band no wider than 0.5001 and three hold none |
| Coverage and small counts of cells bias the pool | survives as rules: 60 cells a place, and a slope past 3 standard errors keeps the well covered cells; the slope is 1.3 over 1,991 cells |
| The scan lacks bounds on the weight's index, the block size, the order of rates and 32-bit codes | survives: refused, with a test; no place comes near them |
| An empty answer counts as a file, other errors quicken the pace, a missing file counts as held | survives: repaired, with tests |
| Closed-form scale cancels on extreme values; half at the last magnitude is missed | survives: computed over the other cells directly, in 8 ms for 97 places; a half at the last magnitude counts |
| S-1 and S-3 do not say what a failure means; nine places share one seed | survives: stated |
| `noise_map` differs near 1e308, on negative zero and on infinities; `cover` on empty times and 32-bit paths | refuted for the images, which hold none; `cover` now refuses or converts |

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `f1e5c1ead`)

| Finding | Disposition |
|---|---|
| Unlike tails or a shared component break the pooled rate | refuted for the joint rate with unlike tails, which is a sum over places that the pool counts; survives for a component the null cells share and the target lacks: the eight cells beside each target must match the others or no target opens |
| An image without its PSF file counts toward coverage | survives: left out |
| A target's own coverage is unchecked | boundary: images are chosen by holding the target's path, and the weight floor is set at its center |
| Two places can hold the same null cell | boundary: it widens the error of the bar and does not move it; stated |
| A copied PSF file passes the ceiling's check; a truncated file counts as held | survives: both repaired |
| The mask is found by value and not decoded | boundary: the cutout service drops the integer; the `masks` table audits every cutout before the targets open, with a measure of its own since the last reviewer |
| `noise_map` on negative zero | refuted: no score depends on the sign of a zero |
| Star and galaxy flags are not reported apart; the help names the wrong folder | survives: both repaired |
| S-4's sentence on the reversed list cannot fail | boundary: it is the reason for the prediction, not its test |
| Body scores are rounded to 0.01 before they meet the bar | survives: kept as computed |
| Empty pools and groups raise instead of refusing | survives: an empty pool refuses, an empty group prints as such |
| Two counts have no tracked source | survives: one gets a table, the other says so |
| The card test uses 21 rates and the search 501 | refuted: the search uses 77, and both take sums seven at a time; the replay of the tracked body matches at 77 |

## Last reviewer (the Advisor, from a fresh session with a packet, on `0813ebb5e`): proceed after fixes

| Finding | Disposition |
|---|---|
| The audit of masks finds the band with the rule it audits, so it cannot fail, and `open` does not read it | survives, and is the best finding of the review: the pixels left within 1.0 of the least value are now counted apart from that rule, at most 4 in 4,450 cutouts; a place above 50 stays closed; a test holds a band 0.6 wide |
| The error of the count beside the targets assumes independent cells | survives: the error is the spread over places, and the record dates the change after the first look |
| The record still said that this count was not looked at | survives: 20 of 200, stated |
| Rules set with passing values in view are guards and not tests | survives: stated |
| S-5's limits assume 97 targets | survives: they shrink in proportion |
| Sidelobes of a bright target can reach the cells beside it | survives: stated |
| `open` does not check the lists it takes its places from | survives: added |
| Coverage counts footprints and no masked pixel | survives: stated |
| One uncovered target would end `open` with no table | survives: it is written as uncovered |
| Two slopes on coverage stand in two files | survives: both dated by their cells |

## Hosted round (Codex, on `548fc4a40`)

| Finding | Disposition |
|---|---|
| A place without an audit of its masks, or with one of no image, counts as clean | survives: it is closed and leaves the pool |
| The paths of a family run in a serial loop | survives: one table computation with the bits of the loop, equal at 27 places; a pool of processes is slower |
| A pool too small for the level lets the targets open | survives: `open` refuses below 1,939 cells |

Two changes came after this round and no reader saw them: the three repairs above, and a steady pace of requests, since
the log of 2,300 requests shows that a slower one is refused no less.
