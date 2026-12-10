# Review record: cd-alternativity-moment-max

The change adds a local-search test of the hypothesis that top-dimensional zero divisors maximize
R(a) = tr M_a^2 / |a|^4 on the unit sphere of the Cayley-Dickson algebras. The record is
[docs/evidence/cd-alternativity-moment-max](../../../evidence/cd-alternativity-moment-max/README.md).

- Tier: T3 by `workspace/review_tier.py`: over 300 changed lines, in ten files.
- Readers: `codex` (gpt-6.2-sol, high) and `agy` (gemini-4-neon-high), on one brief with six claims, read-only. Both
  ran independent computations with seeds from indices 28 to 31 of the ANU draw of 2026-11-30.

| # | Reader | Finding | Verdict | Outcome |
|---|---|---|---|---|
| 1 | codex, agy | `--check` and `--replay-full` fail on a second platform. Certificate numerators of the best point were compared exactly; unperturbed sign-vector starts on stationary points escaped or stayed by the platform's rounding; iteration counts, end-value bins and a finite-difference Hessian moved | survives | sign-vector starts carry the seeded 1e-3 perturbation; the replay checks the stored certificates exactly in integers and compares the other certificate fields; iteration counts and bins left the record; the Hessian is analytic |
| 2 | codex, agy | `research_state.py --check` rejects status `exploratory` for a numerical claim, and the draft PR body said it passed | survives | the claim is `established` for its bounded observations. The earlier pass ran on the workstation before its fast-forward completed: the merge had stopped on an untracked record |
| 3 | codex, agy | The verdicts accept failing inputs: C1 read rounded bins and passed an empty one, P1 read cached counters, NaN evaded the count, C2 skipped the certificate | survives | the verdicts read unrounded excesses and deficits, reject nonfinite values and empty kinds, and C2 includes the certificate; 14 parametrized mutations test them, and a nonfinite end point raises |
| 4 | codex, agy | Prose exceeds the record: the spectrum of every Gaussian end point was claimed while one per d was stored, and 1e-14 fails at d = 64 (1.155e-14); 256 of the predicted 930 two-blades ran at d = 32; "most tangent eigenvalues are zero" is false | survives | the record stores the largest spectrum distance over every start at the bound; every two-blade runs through d = 32; the analytic Hessian gives nullity 11 at each d, and the README states it |
| 5 | codex | Git orders the predictions (c87a9f110), the erratum (bf176c20d) and the record; it cannot date first inspection | survives as a boundary | the README and the claim say so |
| 6 | agy, codex | The README cited 128 without BCDI Corollary 4.8; Propositions 3.13, 3.17, 3.20 and Corollary 4.8 give R <= d^2/8 - d + 8, 104 at d = 32 | survives | checked by hand; the README states the bound and its proof |
| 7 | codex, agy | The 42 supports that reach 88 at d = 32 are the supports {i, j, j + 8, i + 24} of the Theorem 8.2 lifts of the 42 sedenion assessors | survives | the record checks the set equality in integers |
| 8 | codex | A proof sketch that R <= 88 on A_5 (below) | open | recorded as a lead for its own check and a Lean statement; neither the record nor the README relies on it |
| 9 | codex, agy | The stationary end values of the first record, such as 304/5 = 60.8, are saddles of R: maxima on a coordinate support with ascent off it. agy further conjectures that every critical point below the bound is a strict saddle, and that the doubling (a, i a)/sqrt 2 maps a saddle of value R to one of value 4R - 8 | open | leads, each with its falsifier in the reports; the present record ends no start below the bound |

## The proof sketch of finding 8

- **Reduction.** BCDI Proposition 3.10 gives R - 32 = q^4 (R(b) - 32) for the projection of length q of a onto the
  complement of C_5, so a maximizer lies in that complement.
- **Block form.** Write a unit vector there as four octonion blocks (x, u + y, z, v + w), with x, y, z, w imaginary and
  u, v real. R - 32 is then six pair terms in the norms and inner products of the blocks, plus one four-block term with
  the associator <[x, y, z], w>. The reader checked the coefficients against all 40,920 degree-four monomials of the
  repository's multiplication: 735 nonzero, 0 discrepancies.
- **Bound.** The pair terms sum to at most 64. A 2 x 2 matrix argument with the alternating associator form bounds the
  four-block term by 384 |x| |Y| |z| |W| <= 24. So R <= 32 + 32 + 24 = 88.
- **Equality.** Equality holds exactly at the lifts (b, +-i_4 b)/sqrt 2 of unit sedenion zero divisors.

The matrix argument in the bound is the step that needs an independent check before any record cites the result.
