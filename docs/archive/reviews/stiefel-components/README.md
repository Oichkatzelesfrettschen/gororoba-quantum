# Review record: components of the Stiefel zero-divisor set and the unit eigenspace

Subject: pull request 1507, tier T3. It adds the component computation to `docs/evidence/stiefel-pfaffian-higher`, closed forms to
`docs/evidence/cd-sign-pauli-structure`, one item each to the associator and clock records, and `docs/evidence/cd-unit-eigenspace`.
Each brief gave the claims with their falsifiers and asked for the reader's own computation.

## Readers

| Reader | Subject | Outcome |
|---|---|---|
| agy, gemini-4-helium-medium | components and closed forms | 6 findings, all fixed |
| opencode, Iceman | the same, resolved head | 3 findings: two fixed, one declined |
| agy, gemini-4-neon-high | the same, resolved head | 7 findings, all fixed |
| opencode, Iceman | the same, resolved head | 3 findings, all fixed |
| Advisor | the same | its items fixed before the T3 pass |
| agy, gemini-4-neon-high | unit eigenspace, claims M1 to M8 | the counterexample holds; Corollary 4.5 open, with a candidate partner |
| grok, high effort | unit eigenspace, claims M1 to M8 | the counterexample holds; Corollary 4.5 open |
| opencode, Iceman contributor | unit eigenspace at `4856cd3d6` | all claims hold but one check; 2 findings, both fixed; no counterexample to the conjecture in 7,766 more pairs |

## Findings that changed a statement

| Finding | Disposition |
|---|---|
| Proportional fixed vectors lower the degree of the restricted polynomial | Fixed: each vector has its own base, and a degree drop fails |
| The quadratic character was read at points not shown to be smooth | Fixed: a derivative along the second axis at each point, with a control that rejects a singular one |
| The lift from the prime to characteristic zero lacked the projective step | Fixed: the plane is taken projectively, finite and flat over the base |
| The covering argument could be shortened | Declined: the shorter form skips the smooth point it needs |
| `--check` trusts the stored factorization at n = 8 | Stated in the README; the symmetry at n = 8 is recomputed |
| Corollary 4.5 was called false because its proof fails | Fixed: the step fails, the statement is open. agy's partner b = a v is recorded as a conjecture and tested on 49 integer pairs |
| A shared consequence was read as evidence for the partner | Removed: the two kernel vectors that every Stiefel element has prove nothing about it |
| "for every n >= 6" rests on three levels | The README says n = 5, 6 and 7, and lists the general statement as open |
| The 2009 eigentheory paper prints an A_5 element of multiplicity 4 | Added: the README credits Question 9.2, and the script confirms the element |
| `--check` accepts wrong coordinates for the element of Question 9.2 | Fixed: the script builds the element from its printed form and compares |
| "5 a~ up to scale" is undefined | Fixed: the control is written out |
| An oddness argument was offered for the conjecture | Withdrawn before review: the form is not skew for a general v, and the pairings that are skew reach rank 13 of 14 |

## Hosted round

Codex read `49cd27192` and left one finding: the seven retained points were evaluated serially, since the pool starts at 64 items. Fixed with `min_items=1`; the check fell from 34 to 26 seconds.

## Added after the readers

The row of n = 9: the prediction (g irreducible of degree 124, D not a factor, both characters) was written before the run and holds. The argument is that of n = 6 to 8, unchanged. On the Advisor's word the prediction
stands beside the data. Pull request 1508 landed first with proofs of the two sign degrees, so this change drops its own and links them.

## Checks

The six gates core-stiefel-components, core-cd-sign-closed-forms and core-cd-unit-eigenspace, each with its self-test, pass through `sh ci/pr_checks.sh gates`.
