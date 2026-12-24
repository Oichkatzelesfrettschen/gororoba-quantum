# Review record: Gram-moment levels record (gororoba-quantum PR 1394)

Tier T3 from `workspace/review_tier.py`: over 300 changed lines and a path under `ci/`. The pair read head aafc95ac2 on
one [brief](brief.md); the fixes landed as 7fad7ddf5. At the T3 offer the owner chose grok high, which read the resolved
head 0480ab14d on a [later-pass brief](brief-later.md); its fixes land in the commit that adds that brief. Raw reports
stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-4-neon-low | aafc95ac2 | report, 5 defects and one wording note, a proof that m is a level; tree unchanged |
| opencode | opencode-go/subq-savant-1.4-free#high | aafc95ac2 | report, 11 findings and three notes in its claim tally and conjectures, static reading only (its session refused the interpreter and git log); tree unchanged |
| opencode (optional second free seat) | flint-v1.1, hy4-flash and mimo-v2.6-flash, free Zen rows | - | not run: `provider.free-limit` on all three, 2026-12-23T19:34Z |
| Advisor | advisor tool | 22d0a6d38 with this table | see "Advisor" |
| opencode (owner's choice before the merge) | beam-contributor#high and iceman-contributor-free (Go free rows), deepseek-v4.1-flash-free#high and hy4-flash-free#high (Zen free rows) | 507e67366 on the [third brief](brief-third.md) | four reports; each ran the tests and the self-test; every verdict confirmed; tree unchanged |
| Codex (hosted) | one round | 9c7d18cfe | three findings, P1 each; see "Hosted round" |
| grok | grok-4.7, high, in the review sandbox on an export limited to the cited files | 0480ab14d | report, three proofs, four findings; reran the README numbers against result.json in plain Python; did not run the producer; tree unchanged |

agy ran the self-test, the tests and `validate`, compared three n = 10 brackets with a dense eigensolver (each value lies
inside its bracket) and recomputed the L2e means under r = 0 and r = 1 for the two skipped supports.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 1, Savant 5; see row 28 | the normalization ranges read 0.984 and 0.996 where the minima are 0.983468 and 0.996503 | Fixed in 7fad7ddf5: 0.983 and 0.997, from the stored `truncation_summary` |
| 2 | agy 2 | "another integer on 35" counts occurrences; the supports are 28 | Fixed in 7fad7ddf5: both counts stand in the record and the README |
| 3 | agy 3, Savant 9 | `validate` leaves derived fields of L3 and L4 and several README ranges unchecked | Fixed in 7fad7ddf5 for the L3 and L4 fields that follow from stored fields; the ranges are stored and recomputed. `validate` did not recount M_1 from the support (Advisor); since the hosted round it recounts M_1 and the mixing letters on all 28 supports of L3 and L4. Boundary for a value that only the computation decides (a degree, a bracket end, ln N_J, a second moment, a fixed dimension): `--check` guards it, and the docstring says so |
| 4 | Savant 9, second half | several self-test lines have no failing partner | Fixed in 7fad7ddf5 for the root floor, the difference rank and the mixing-letter count. Boundary for the rest: a comparison with a closed form or an independent implementation (Poisson, rho* near 0, the merged truncation rule, the sign table) |
| 5 | agy 4 | L3c also tests k = 224, which the predictions do not name | Fixed in 7fad7ddf5: the bands are keyed by the predicted degrees |
| 6 | agy 4, Savant 10 | the upper bounds of L4b and L4c read a floored ratio | Fixed in 7fad7ddf5: they read the stored ceiling |
| 7 | agy, question 1 | "exceeds it by at most one step" understates the calibration, which is exact on 60 of 60 | Fixed in 7fad7ddf5 |
| 8 | Savant, claim 1 | the calibration accepts one step outside the exact bracket, and the prediction asks for inside | Boundary: a float value inside [F, F + 1] / 1024 rounds, after the outward offset, to F or F - 1 below and F + 1 or F + 2 above, and F + 2 is reached when lambda lies on the grid (the n = 5 witness with lambda = 8 gives 8193 = F + 2). The equality that 7fad7ddf5 required would fail there although the prediction holds; it was removed in the second-pass commit. The rounded ends cannot separate a lower end inside the bracket from one up to a step below it, so the rule is necessary for the prediction and not sufficient (Advisor); the README states the rule, that limit and the exact bracket on all 60 supports, a count the record stores |
| 9 | Savant 1 | the Lanczos end at n >= 10 is a Ritz value plus an offset and certifies no upper bound | Boundary, stated in the README since 7fad7ddf5: the end is an estimate; L1b uses exact ends alone, and L1a and L1c use it through the level means |
| 10 | Savant 2 | the closed-form sign row is tested to n = 6 only | Fixed in 7fad7ddf5 with n = 8 and 10, and again after the hosted round: the self-test compares the whole table at n = 1 to 7 and 512 pairs per level at n = 8 to 20 |
| 11 | Savant 3 | "rises through n = 20", though the mean at n = 15 lies below the mean at n = 14 | Fixed in 7fad7ddf5 in the README and the map row |
| 12 | Savant, claim 4 | "ln n fits all sixteen levels" goes beyond the holdout rule | Fixed in 7fad7ddf5: the sentence is gone, and the README leaves a slow power open |
| 13 | Savant 4 | mu >= 2^(1 + n - rho), with the factor 2 from J = 1 1^T | Partial. The coset-constant diagonals hold and stand in the README. Refuted for J: a signed permutation l gives l J l^T = (l 1)(l 1)^T, and J is not fixed on three supports tested at n = 5 and 6. This session found the second factor: left multiplication by the top unit, which lies in the block d = 2^(n-1) |
| 14 | Savant 6 | the map row states the normalization as exact and the second moment as at its floor | Fixed in 7fad7ddf5 |
| 15 | Savant 7 | the skip of supports with fewer than three levels is a rule made after the predictions and changes a denominator | Boundary, stated in the README: 298 of 300 at n = 5; agy's bounds with r = 0 and r = 1 keep the verdict |
| 16 | Savant 8 | L3d and the lambda in L3c use the bracket midpoint | Fixed in 7fad7ddf5 for L3d (exact upper end). Boundary for L3c: the midpoint moves the ratio by less than 1e-5, and the README says so |
| 17 | Savant 11 | the chi-square and Kolmogorov-Smirnov values are outside the record, and the second is not labeled | Fixed in 7fad7ddf5: both are labeled exploratory |
| 18 | Savant, conjectures | m is not always a level: x = 1 + i + j + k at n = 2 | Refuted: the argument evaluates x x where A = L_x^T L_x is left multiplication by conj(x) x = 4 there, so A = 4 I. agy's proof that A e_0 = m e_0 holds; this session checked it on 18 supports at n = 2 to 7, and it stands in the README |

| 19 | grok, new 1 | "a factor whose logarithm is small against J" fails at n = 7, m = 112, k = 112, where ln F = 2.68 = 0.45 J | Fixed in the second-pass commit: the README gives the largest |ln F|, 10.7, and |ln F| / J from 0.45 (the sign corrected after the Advisor read; ln F is negative where the ratio exceeds 1); the map row, which grok also named, follows after the hosted round at k = 112 to 0.02 at k = 3584, recomputed from result.json by this session |
| 20 | grok, new 2 | `validate` requires m among the integer levels and not the eigenvector e_0 that its message names | Fixed in the second-pass commit: the message reads "m is a level of every support". Boundary: A is not stored; the self-test and the tests check the column A e_0 on four supports, and the identity is proved |
| 21 | grok, new 3 | a unit test still accepts the calibration that 7fad7ddf5 had tightened | Refuted in part by row 8: the rule it accepts is the verdict's again. Fixed in the second-pass commit: the test also pins the upper end F + 2 of the grid-point witness |
| 22 | grok, new 4 | the docstring of `mixing_letters` says L_t commutes with every other letter | Fixed in the second-pass commit: "with each of the others", meaning the letters that do not mix the sides |
| 23 | grok, claim 6 | the consequence extrapolates g ~ a + b ln n above n = 20 and J ~ 2.7 x above n = 9 | Fixed in the second-pass commit: the sentence names both as untested premises |
| 24 | grok, questions | proofs that L_t anticommutes with every L_p outside {0, t} and that pairs across the sides have zero defect, so mu >= 2^(1 + n - rho) holds on every support; equality fails at n = 2, support {1} (16 against 8) and n = 4, support {1, 10} (64 against 16) | Adopted in the second-pass commit. This session checked the doubling rule against `cd_sign` at n = 1 to 8 (0 mismatches) and recomputed both counterexamples; the tests pin them and the anticommutation at n = 3 to 7, and the self-test pins the doubling rule at n = 1 to 7 |

grok rechecked rows 1 to 18: the fixed rows match the diff and the record, the boundaries hold (the midpoint shift is at
most 8.1e-6, and the L2e means with the skipped ratios at 0 or 1 are 0.5869 and 0.5936), and the J refutation of row 13
holds (36 of 44 letters of the n = 5 control carry both signs).

Another session working on the same program suggested the bound lambda <= m^2; it stands in statement 1 of the README
with its one-line proof since 7fad7ddf5.

## Advisor

The Advisor read head 22d0a6d38 with the table above. It confirmed rows 1, 2, 4 to 7, 9 to 18 and 20 to 23 and changed
four: row 8 from Refuted to Boundary (the rounded ends admit a lower end up to a step below the bracket), row 3 narrowed
(M_1 is not recounted by `validate`), row 19 (the sign of ln F) and row 24 (two computed ranges without a test). It asked
for tests that pin the README numbers no check retained: the exact calibration on 60 of 60, the largest |ln F| and the two
named ratios, M_1 against `letters`, the doubling rule and the anticommutation at n = 7. It also asked for the sentence of
the acceptance criterion: the README now says the levels do not decide whether lambda / m is bounded. All land in the
commit that adds this section; none touches a source of the record, whose bytes stand.

The owner chose no further reader at the second T3 offer, on head 9c7d18cfe.

## Hosted round

| # | Finding | Disposition |
|---|---|---|
| 25 | an unmarked test reads the retained result and pins its numbers, so a pull-request workflow runs a record check | Fixed in the commit that adds this section: the test is gone. The record stores the calibration count and the ranges of ln F, `validate` recomputes them, and the on-demand record gate runs both; the tests keep constructed inputs |
| 26 | the anticommutation test multiplies 128 pairs of dense matrices serially, above the 100 ms bound of a serial loop | Fixed in the same commit: the identities are array operations on sign tables, 15 ms at n = 3 to 7. The same defect stood in the self-test, whose n = 10 table took a million serial sign calls; the self-test now takes 0.3 s in place of 2.2 s |
| 27 | the map row places the gap ratio between GOE and GUE at n = 5 to 8, and the mean at n = 5 is 0.507, below GOE 0.5307; it also calls the ratios exact | Fixed in the same commit: below GOE at n = 5, between the two at n = 6 to 8, with the ratios marked as float from exact levels. No local reader found it |

## Third local pass, after the hosted round

The owner answered the merge question with these readers. All four confirm the lower bound on mu, the array identities, the
verdicts against predictions.md and the dispositions of rows 19 to 27.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 28 | iceman 1 | "0.997 to 1.005" at k = 3584 excludes the stored extremes 0.996503 and 1.005026 | Fixed in the commit that adds this section: the intervals of statement 3 are rounded outward, which replaces the rounding to nearest of row 1 |
| 29 | hy4 1 | the self-test loop of 6,656 `cd_sign` calls at n = 8 to 20 is serial, and the self-test takes 0.3 s, above the 100 ms bound | Refuted: the bound applies to the loop, which takes 17.5 ms (five runs, 17.2 to 17.5); imports and other controls take the rest |
| 30 | hy4 2 | the gate estimate reads 760 s and the README gives up to 1,083 s | Fixed in the same commit: 1,083 s |
| 31 | hy4 3, beam 3, iceman 3 | ln F uses the midpoint of the lambda bracket, and 10.7 is tight at the bracket ends | Confirmed and stated in the same commit: the largest value at either end is 10.69988. beam's estimate of 1.3 for the width effect is refuted: it is 0.022 |
| 32 | hy4 4, DeepSeek 4 | the cell (n = 7, m = 112, J = 6) and the shift below 1e-5 are in no stored field | Boundary: both follow from stored entries, which `--check` recomputes; hy4 and DeepSeek confirm them by hand |
| 33 | hy4, conjecture | equality of mu for n >= 5, m >= 3 and rank at least n - 2 | Refuted by an exploratory enumeration of this session: at n = 5 the support {0, 1, 15, 17} has rank 3 and mu = 96 against 8. The README states how often the bound is exceeded |
| 34 | DeepSeek 2 | "on every support of the record" goes beyond the four L4 supports that store blocks | Fixed in the same commit |
| 35 | DeepSeek 3 | four and nine supports make thirteen; the fourteenth is unnamed | Fixed in the same commit: the n = 5 support of the self-test |
| 36 | DeepSeek 1 | the calibration rule is weaker than the text of the prediction | Boundary, as row 8: necessary and not sufficient, stated in the README, with 60 of 60 exact in the record |
| 37 | beam 1, 4 and 6, DeepSeek 5 | above n = 7 the sign row is compared on 512 fixed pairs per level, which leave out b = 2^(n-1) | Boundary: a sample, stated as one; the closed form is the same code at every level |
| 38 | beam 2, iceman 2 | the count of mixing letters is 0 by the proof, so it is no empirical property | Boundary: the README derives the 0 and gives the count as a check of the producer |
