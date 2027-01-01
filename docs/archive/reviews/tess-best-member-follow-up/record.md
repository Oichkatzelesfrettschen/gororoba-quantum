# Review of the best-member test and of the verdict of CCD 4

Tier T3. The brief asks if the rank test is valid, if the figures follow from the records, if the second look is sound, if the text claims more than the test, and if the mutant can see the model error. Every reader computed the figures again from the records with code of its own.

## First reader: Gemini Neon high, at be39e66cd

| # | Finding | Disposition |
|---|---|---|
| 1 | Leaving out the places that cross the best member's track removes the copies of its own noise peak, so the test passes noise too often | Confirmed and stated. `noise_rank.py` gives 1.0 to 1.35 percent (1.1 to 1.7 in its first form, with a fifth of the trials). The places must go, since a planted body would light them. Later resolved by the rank against eight orientations |
| 2 | Places with more scored members than the peak stay in the null | Boundary: it raises p, and it touches 32 of the 1,000 null tracks of chip 3 and no other row |
| 3 | The null tracks lie close together and are tested as independent | Boundary: the rule was set beforehand |
| 4 | Two looks give 7.4 percent and not 5 | Fixed: stated; the verdict lies more than 6 standard errors away |
| 5 | Three sentences leave out the flux, the spread of the bodies or the level of the limits | Fixed in ef18c24c9 |
| 6 | The members are picked by the true path in sector 59 and not by a measured peak | Boundary: stated in the result, and a row of its own in the work ledger |
| 7 | The types of a test fail | Fixed in ef18c24c9 |
| 8 | The scorer does not check that both arms hold the same bodies | Fixed in ef18c24c9, with a test |
| 9 | `shared_bins` runs 0.4 s on one core and counts too few shared bins within 3 pixels of the edge of the search area | Boundary: the records are bound to this code; the edge holds under 5 percent of the places |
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
| 1 | Chip 4 passes 1 null track where 10 are expected | Stated, with its effect. 2,000 fresh tracks pass 13 times with the same rank, so the low count was largely a matter of the draw |
| 2 | Five of eight peak reads have no member, so B6 could not fail on them | Stated; the numbers of members equal the retained ones |
| 3 | "By the rule set beforehand" does not fit the second look | Fixed |
| 4 | The checks of a pull request did not run on the last head | Fixed: run in the pinned environment |
