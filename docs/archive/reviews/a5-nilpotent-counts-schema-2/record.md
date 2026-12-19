# Nilpotent count record, schema 2: review record

PR 1314 extends `docs/evidence/a5-nilpotent-idempotent-counts/` with doubling parameters, seeded generic sign
tables and two-term kernels over finite fields, and adds ledger rows A5-763 to A5-765. `workspace/review_tier.py`
reads tier T3 from the diff (1161 changed lines, 7 files, structured data). The reviewed head is d4cb9da60; one brief
(ignored `docs/local/briefs/a5-counts-parameters.md`, built from `workspace/review-brief-template.md`) went to every
reader, and every reader ran read-only with `git status` clean afterwards.

## Readers

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `agy --model gemini-4-neon-low -p BRIEF` from the worktree | report, 6 findings and 2 conjectures |
| opencode `opencode/muse-ember-1.1-free` | `workspace/opencode-redteam.sh` | refused: provider free-usage limit reached |
| opencode `opencode-go/subq-savant-1.4-free` | `workspace/opencode-redteam.sh` | report, 12 findings and 1 conjecture; read access stopped at the worktree, so it read neither the workspace guide nor git history, and the worktree moved to the agy fixes during its read |

The hosted Codex round is skipped under the owner's ruling of 2026-12-18 (no hosted round until 2026-12-21). The
Advisor tool is absent from this session; the last review goes to the owner as a question.

## Dispositions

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

## Open hypotheses

- agy, conjecture A: every two-term kernel dimension is a multiple of 4 and at most D / 2 - 4. The multiple-of-4 part
  is asserted to D = 256 by `annihilator_strata.py`; the bound is untested.
- agy, conjecture B, and Savant, H1: a stratum correspondence explains the equal D = 32 counts 168 and 168. Cheapest
  test: tabulate the block-determinant census at D = 32 by stratum (low-low, doubling unit, high-high, cross).

## Validation

At a9af27282 on the compute workstation (CachyOS WSL, Python 3.14.7, NumPy 2.5.4): `--check`, both self-test modes,
pytest, ruff, mypy, `ci/seed_provenance.py --check`, `ledger.py --check` and `scripts/check_markdown_links.py
--root .`. `result.json` sha256 `6b1a0ebdcbd549115e6af34345b154bcff380fdd90feb0c07c4fb0d793bf0912`.
