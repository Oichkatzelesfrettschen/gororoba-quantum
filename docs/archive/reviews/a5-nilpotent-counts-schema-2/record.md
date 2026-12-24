# Nilpotent count record, schema 2: review record

PR 1314 extends `docs/evidence/a5-nilpotent-idempotent-counts/` with doubling parameters, seeded generic sign
tables and two-term kernels over finite fields, and adds ledger rows A5-763 to A5-765. `workspace/review_tier.py`
reads tier T3 from the diff (1161 changed lines, 7 files, structured data at d4cb9da60). The first pass read
d4cb9da60 on one brief. The second pass, chosen by the owner, read the resolved head fe4fada65 (the branch with main
merged) on one self-contained later-pass brief that embeds the changed files and the first pass's dispositions. The
briefs stay in the ignored `docs/local/briefs/`, built from `workspace/review-brief-template.md`. Every reader ran
read-only with `git status` clean afterwards.

## Readers, first pass (d4cb9da60)

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `agy --model gemini-4-neon-low -p BRIEF` from the worktree | report, 6 findings and 2 conjectures |
| opencode `opencode/muse-ember-1.1-free` | `workspace/opencode-redteam.sh` | refused: provider free-usage limit reached |
| opencode `opencode-go/subq-savant-1.4-free` | `workspace/opencode-redteam.sh` | report, 12 findings and 1 conjecture; read access stopped at the worktree, so it read neither the workspace guide nor git history, and the worktree moved to the agy fixes during its read |

## Readers, second pass (fe4fada65)

| Reader | Route | Outcome |
|---|---|---|
| opencode `opencode-go/glm-5.3#high` | `workspace/opencode-redteam.sh --visibility public` | report, 2 findings and 2 conjectures |
| opencode `opencode-go/hy4#high` | the same | report, 5 findings and 4 conjectures |
| opencode `opencode-go/subq-savant-1.4-free#high` | the same | report, 3 findings and 1 conjecture; the model of the first pass, so no new model family |
| vibe `zai-glm-5-3-flash-vibe-free` | `workspace/vibe-review.sh` in tmux, on a 2.4 MB copy of the changed and cited files | report, 6 findings and 2 conjectures; a first run on the whole tree stopped when its export filled the scratch disk |
| NVIDIA `nemotron-3-ultra-550b-a55b`, then `nemotron-3.5-super-vl-120b-a12b` | `nvidia-api/` rows of the same launcher | failed: the owner asked for this seat and it produced no report; each model spent its 16384 output tokens before any report text (`finish_reason` length) |
| opencode Zen free rows | none | not run: the shared free limit was closed until 2026-12-22T05:25Z |
| opencode iceman rows | none | not run: the launcher refuses them; hy4 took the seat |

## Dispositions, first pass

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1 | agy | `GENERIC_SEED = 20261219` is a date literal, against the repository seed rule | Fixed in 94c373621: seed 23436 from ANU QRNG draw `docs/evidence/anu_qrng/draw-2026-12-19T195420Z.json` index 0, with an allocation row; the hosted `tests` lanes of d4cb9da60 had failed at `test_code_seeds_are_accounted` on this literal |
| A2 | agy | the relative sign does not flip the block determinant; it cancels | Fixed in 177cf56e1 (README and A5-764) |
| A3 | agy | "the norm form, not the field" and "disjoint sets" overstate | Fixed in 177cf56e1: scoped to characteristic other than 2; disjointness narrowed to two-term zero divisors against square-zero elements |
| A4 | agy | `validate` skips the schema, the control lists and the two-term totals; controls keyed on (n, p) can collide | Fixed in 94c373621 |
| A5 | agy | the validate test builds a partial result | Fixed in 94c373621: the count check is tested directly, and a schema test is added |
| A6 | agy | falsifier `none` on A5-763 to A5-765 | Refuted: `ledger.py` defines `none` as the falsifier of a theorem |
| S1 | Savant | the D = 32 histogram is labeled exploratory while `annihilator_strata.py` already asserts it (gate `core-043`) | Fixed in d389307e4: README states the agreement; predictions.md keeps its pre-run text |
| S2 | Savant | `validate` compares the constant `f2_kernel_dimension` with itself | Fixed in d389307e4: the vacuous check is removed; `f2_rank_other_than_half` carries the test |
| S3 | Savant | `gram_spectrum_holds` lacks a negative control | Fixed in d389307e4: a test exercises the false branch |
| S4 | Savant | no test discriminates the order of the doubling parameters | Fixed in d389307e4: e_1^2 = g_1, e_2^2 = g_2, e_3^2 = -g_1 g_2 at (2, 5), and (1, -1) against (-1, 1) |
| S5 | Savant | N(e_k) = -(coefficient of e_0 in e_k e_k) fails at k = 0 | Fixed in d389307e4 |
| S6 | Savant | the Pfister notation lacks its convention | Fixed in d389307e4: the tensor product form and <<a>> = <1, -a> (README and A5-763) |
| S7 | Savant | the docstring overstates the declared map | Fixed in d389307e4: levels 1 to 5 |
| S8 | Savant | k carries two values in the README | Fixed in d389307e4: h = 2^(n-1) in statement 6, A5-763 and the docstring |
| S9 | Savant | "equivalently" links two separate facts | Fixed in d389307e4 |
| S10 | Savant | "sum of the squared coordinates" holds only for cd_core | Fixed in d389307e4 |
| S11 | Savant | the parameter -1 count at n = 1 is pinned only by the self-test | Refuted: the cd_core control (1, 3, False) pins 0 idempotents in `--check`, and the declared map equates parameter -1 with cd_core |
| S12 | Savant | the F_2 self-test control would misfire on a pair of rank D / 2 | Fixed in d389307e4: the control picks a singular pair whose rational rank differs from D / 2 |

## Dispositions, second pass

Every row marked Fixed is fixed in 818e5aadf; c20e22e32 regenerates `result.json`.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| G1 | GLM-5.3 | `validate` compares each count with the row's own `formula_*` field, and pins the D = 32 histogram only by its total | Fixed: `closed_forms(n, p)` recomputes the formulas, and both histograms are pinned |
| G2 | GLM-5.3 | A5-763 says the n = 1 count follows the square class of -g_1; g_1 v^2 = 1/4 gives g_1 | Fixed: the count is 1 + chi(g_1), in the ledger, the README and the script comment; the F_3 rows of the record contradicted the old text |
| H1 | hy4 | the counts fail at a zero parameter, which "every doubling parameter" and "every nonzero parameter vector" admit; at (0, 1) over F_3, 18 idempotents against 12 | Fixed: every g_i nonzero is stated in the README, A5-763 and the status note, and two controls carry the degenerate counts |
| H2 | hy4 | `validate` runs on the recomputation and never on `result.json` | Fixed: G1's checks, and a test that runs `validate` on the retained record and on seven forged copies; `--check` still compares bytes |
| H3 | hy4 | tr G = 2D holds by construction, and each negative Gram test fails both conditions | Fixed: the docstring and statement 9 say so, and each test matrix now fails one condition alone |
| H4 | hy4 | S8's fix missed the status note, which keeps an undefined k | Fixed: h = 2^(n-1) |
| H5 | hy4 | "four controls" over a table of five | Fixed: seven, with the two new ones |
| T1 | Savant | H1's defect, with (1, 0) over F_3 as the counterexample | Fixed with H1 |
| T2 | Savant | G1's defect; `declared_map` levels and an empty odd-prime table also pass | Fixed: both are pinned |
| T3 | Savant | the point-count formula of "Counts over odd finite fields" lacks its determinant hypothesis | Fixed: the section states that the cd_core norm is a sum of m squares, the case it proves |
| Z1 | vibe | H1's defect, with 6 idempotents and 1 square-zero element at (0, 1) | Fixed with H1. The counts are refuted: they take e_2 e_3 = 0, where the doubling gives e_2 e_3 = -e_1, and the control measures 18 and 9 |
| Z2 | vibe | H4's defect | Fixed with H4 |
| Z3 | vibe | `validate` leaves `gammas` and `flip` of the case rows unchecked | Fixed |
| Z4 | vibe | the D = 32 histogram and the declared-map levels are unpinned | Fixed with G1 and T2 |
| Z5 | vibe | H5's defect | Fixed with H5 |
| Z6 | vibe | "maps span(e_k, e_k') onto" misleads, since the image is another pair | Fixed: "into ... a pair of the same pairing", which is also right for a singular block |
| O1 | reconciling session | A5-764 leaves out that `finrank_ker_mulLeft_e_add_e` and `finrank_ker_mulLeft_e_sub_e` (gororoba-math) prove the field-independent kernel dimension for `CayleyDickson.Tower` | Fixed: A5-764 and statement 11 cite the theorems; their scope is corrected under D1 |

## Hypotheses, closed

The first pass left two hypotheses open, and the second-pass conjectures of all four readers restate one rule: a
same-half pair has twice the nullity of its low parts, and a cross-half pair h - 4 minus twice it. Ledger row A5-262
already records it, and `CayleyDickson.Tower.alignedPairCount_succ_of_msb_eq`, `alignedPairCount_succ_add` and
`alignedPairCount_succ_eq_zero` prove it at every level for that algebra in gororoba-math
(`lean/GororobaMath/CayleyDickson/TwoTermRecursion.lean`). It gives the equal counts 168 at D = 32. The multiple of 4
and the bound D / 2 - 4 of agy's conjecture A are `four_dvd_alignedPairCount` and `alignedPairCount_add_four_le` in the
same file. Statement 12 of the README cites the rule; the record claims nothing new here.

## Advisor, on f9ef1aa47

The Advisor read last and confirmed the dispositions G1 to O1, the n = 1 count, the degenerate counts, `closed_forms`,
the Gram test matrices, the split 84 + 84 and 2 * 84, and the Q12 comparison.

| # | Finding | Disposition |
|---|---|---|
| D1 | the Lean citations of 818e5aadf claim more than the theorems state: they concern `CayleyDickson.Tower` with the identity as star, and A5-262's own row still reads `survives` | Fixed in the commit that files this record: README statements 11 and 12 and A5-764 name the algebra, the star and the boundary to `cd_core.cd_sign`, as A5-662 does. The claims ledger of gororoba-math marks A5-177 and A5-262 `partial` for the census counts alone; its notes list the kernel dimension and the recursion as proved |
| D2 | the pull-request body keeps the refuted parameter scope, the old digest and the old test count | Fixed: the body is rewritten before the hosted round |
| D3 | the checks of the final head are unread | Boundary: they are read on the last pushed head before the pull request is marked ready |
| D4 | a pass that produced fixes admits a further offer of readers | Boundary: no third local pass. The owner's choice for the second pass already covered the open free rows, two plan models and vibe, and the hosted Codex round reads every fix |

## Hosted Codex round, on aabccb825

| # | Finding | Disposition |
|---|---|---|
| X1 | the 12 generic tables and the parameter cases enumerate serially, since each has one to three index ranges against the pool's threshold of 64 items | Fixed in 069a0cf28: the index ranges of all 41 tables share one `parallel.ordered_map` call. A_3 over F_7 (44 ranges) ran serially for the same reason. A test pins the single map, and another compares shared with separate maps |

## Validation

At 818e5aadf, whose run wrote the `result.json` of c20e22e32, on the compute workstation (CachyOS WSL, Python 3.14.7,
NumPy 2.5.4): `--check`, both self-test modes, pytest (23 tests), ruff format and check, mypy,
`ci/seed_provenance.py --check` and `ledger.py --check`. `result.json` sha256
`01065ec7c9675710b725644aec28b36b4e5332ed735f0359b1ba8eff9ad15331`. At 069a0cf28 the same checks pass with 25 tests
and the same `result.json` bytes; `--check` takes 161 s against 166 s, since A_4 over F_3 holds most of the elements.
Predictions Q11 and Q12 (bc8c46cc5, before the
run) held. The ten hosted checks passed at fe4fada65. `scripts/check_markdown_links.py --root .` fails on main itself,
in two files outside this change.
