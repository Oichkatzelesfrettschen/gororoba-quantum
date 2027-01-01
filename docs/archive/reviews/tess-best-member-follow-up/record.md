# Review of the best-member test and of the verdict of CCD 4

Tier T3. The brief asks if the rank test is valid, if the figures follow from the records, if the second look is sound, if the text claims more than the test, and if the mutant can see the model error. Every reader computed the figures again from the records with code of its own.

## First reader: Gemini Neon high, at be39e66cd

| # | Finding | Disposition |
|---|---|---|
| 1 | Leaving out the places that cross the best member's track removes the copies of its own noise peak, so the test passes noise too often | Confirmed and stated. `noise_rank.py` gives 1.0 to 2.0 percent at the sizes of the chips (1.1 to 1.7 in its first form). The places must go, since a planted body would light them. For detections the rank against eight orientations replaces it |
| 2 | Places with more scored members than the peak stay in the null | Boundary: it raises p, and it touches 32 of the 1,000 null tracks of chip 3 and no other row |
| 3 | The null tracks lie close together and are tested as independent | Boundary: the rule was set beforehand |
| 4 | Two looks give 7.4 percent and not 5 | Fixed: stated; the verdict lies more than 6 standard errors away |
| 5 | Three sentences leave out the flux, the spread of the bodies or the level of the limits | Fixed in ef18c24c9 |
| 6 | The members are picked by the true path in sector 59 and not by a measured peak | Boundary: stated in the result, and a row of its own in the work ledger |
| 7 | The types of a test fail | Fixed in ef18c24c9 |
| 8 | The scorer does not check that both arms hold the same bodies | Fixed in ef18c24c9, with a test |
| 9 | `shared_bins` runs 0.4 s on one core and counts too few shared bins within 3 pixels of the edge of the search area | Fixed after the hosted round: bins outside the range count at its rim, and the test covers the rim. With the members and the places of all 8,436 reads of the records, the old and the new count leave out the same places, so every figure stands |
| 10 | The time of the amendment is one minute off; the docstring lacks a stage | Fixed in ef18c24c9 |

## Second pass: DeepSeek V4.1 Flash high, Mistral 5 Flash and Andorra, at ef18c24c9

| # | Finding | Disposition |
|---|---|---|
| 1 | The simulation behind the share of false passes is not kept (all) | Fixed: `noise_rank.py` and its record |
| 2 | Between the cuts looked at the limit of the second look reaches 11.2 percent and not 9.2 (DeepSeek) | Fixed: the scorer sweeps every cut |
| 3 | "The upper limits" reads as if it covered the first look at chip 4 (DeepSeek, Mistral) | Fixed |
| 4 | That a neighbor takes the place of the body's own member is not shown (DeepSeek) | Fixed: the records name the best member, and with the Sun moving it is another one for every body that passes |
| 5 | At other cuts C3 leaves its range (DeepSeek) | Refuted: C3 is set for the cut of 0.01, and the share that passes must change with the cut |
| 6 | 6.6 standard errors, or 6.4 to 6.7 by other formulas | Fixed: more than 6 |
| 7 | "19,000 to 40,000 places" | Fixed in the result. The prediction keeps its words |
| 8 | Git does not show that the amendment came while the run went on (DeepSeek, Mistral) | Fixed: `more.json` was written at 05:04:00 UTC after 2,339 s, so the computation began at 04:25; the amendment is of 03:06 and came before any body was planted |
| 9 | `read` has no test of its own | Boundary: the control B0 compares it with 128 retained rows |
| 10 | The scorer takes the rows that are off and the rejection from the records (Gemini) | Boundary: two readers computed both from the rows and found the same |
| 11 | The members are picked anew in each arm (Mistral) | Boundary: a search would do the same at the peak it finds |
| 12 | Bodies may depend on each other without sharing a best member (Mistral, DeepSeek) | Boundary: the results of neighbors in the family do not correlate (Gemini: -0.09 to 0.04 over five lags) |

## Advisor, at 482ca058d

| # | Finding | Disposition |
|---|---|---|
| 1 | Chip 4 passes 1 null track where 10 are expected | Stated, with its effect. 2,000 fresh tracks pass 13 times with the same rank, still under the 20 expected; the cause is open |
| 2 | Five of eight peak reads have no member, so B6 could not fail on them | Stated; the numbers of members equal the retained ones |
| 3 | "By the rule set beforehand" does not fit the second look | Fixed |
| 4 | The checks of a pull request did not run on the last head | Fixed: run in the pinned environment |

## The rank against eight orientations, at c248be17d

Andorra: land. Gemini Neon high and DeepSeek V4.1 Flash high: fix first.

| # | Finding | Disposition |
|---|---|---|
| 1 | Four of the 11 passes of chip 3 meet one noise peak; with such tracks as one cluster the upper limit is 1.13 percent (Gemini, DeepSeek) | Confirmed: the scorer computes it, and the page quotes it beside the limit for independent tracks. "At most 1 percent" is withdrawn |
| 2 | The simulation draws square fields and groups up to 41 pixels, chip 4 has groups up to 54 by 10 (all three) | Confirmed: simulated at the size of each chip; the cut falls from 0.0095 to 0.0082 |
| 3 | The places of the first rank are given as a range and those of the second as medians (Gemini) | Fixed |
| 4 | "Chip 4 is not strict in itself" (Gemini) | Withdrawn: it passes under its share in both draws |
| 5 | No count for each orientation (Gemini) | Fixed: the null tracks were read again with them. The transposed four have the lighter high tail on chip 3; simulated noise gives such a gap in 9 percent of images |
| 6 | Upright members outside the image are left out and turned ones are not (Gemini, DeepSeek) | Boundary: 83 rows of chip 3, p raised, none passes; on the page |
| 7 | The scorer takes E1 from the record, skips E2 and drops ties in E4 (Gemini, DeepSeek) | Fixed |
| 8 | The bodies of the second look are not read with the new rank (Gemini) | Boundary: the verdict on the moving Sun rests on the first rank; E5 asks only for the price in bodies |
| 9 | A member with a missing pixel would break `read` (Gemini) | Refuted for its callers: `near` keeps the members that are finite in every bin |
| 10 | The first control at 5856badc4 is no record (Andorra, DeepSeek) | The page no longer cites it; the control at e9a59072c is one |
| 11 | The scorer passes E3 although the limit by noise peak is over 1 percent (DeepSeek) | Boundary: E3 was set as a test against 1 percent and a limit of 2; the page gives both limits and claims no limit under 1 percent |
| 12 | 1,998 tracks of chip 3 are scored and not 2,000 (DeepSeek) | Stated; two tracks have no member with a score |
| 13 | The p of the null tracks are not uniform (DeepSeek) | Confirmed and on the page |
| 14 | The amended runs use the seeds of the first (DeepSeek) | Boundary: the amendment says so; the second reading of the tracks is the same reading with more fields, and the simulation is a new one in other fields |
| 15 | Rounding in E2 (Gemini) | The table is replaced |
| 16 | The pooled rank has no test (DeepSeek) | Fixed: the turns must sum to the rank, and the first turn alone must give the first rank |
| 17 | The branch is inconsistent while the new simulation runs (DeepSeek) | Resolved with its record |

Advisor, at 16ae29501: the page must say that the first rank stays near 1 percent on the fresh tracks as well, and which rank serves detections is the owner's choice. Both are on the page and in the work ledger.

Delta read, Gemini Neon high, at bdfbadcfc: fix first. Fixed: three bodies are lost to the lower cut and not two; the limit of the first rank on chip 3 is 1.28 percent with shared peaks; the spread between images is given at the share of 1 percent; the page says that the choice of rank is open and that the simulations draw separate noise for each orientation. The places of chip 4 are split between the orientations in another way than simulated, which the script now states; the reader's trials with the measured places give larger cuts for the two widest groups, 0.0092 and 0.0099, so 0.0082 stays.

Hosted Codex, at 13366b2a1, two findings. The count of shared bins at the rim of the range: fixed as above. The serial simulation of turn_tails.py: fixed, each image has a generator of its own and runs through parallel.py, 45 s become 7 s, and the figures move from 72, 57 and 50 percent to 75, 54 and 52.
