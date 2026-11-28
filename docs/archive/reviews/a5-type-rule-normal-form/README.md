# Review of the type rule in the normal form (pull request 1056)

The change adds `scripts/a5_type_rule_normal_form.py`, its record `type-rule-normal-form.json`, README statement 24 of
[the transition record](../../../evidence/a5-nullity-transitions/README.md) and ledger rows A5-682 and A5-683. The owner
chose one reviewer and one red-teamer; the Advisor reviews last. Head under review: `ba57ec7a6`, with the compute
workstation's checkout on it before the launch. Local paths in the retained files read `WORKTREE`, `WORKSPACE` and
`SCRATCH`.

| Role | Agent | Run |
|---|---|---|
| reviewer | `codex` on gpt-daybreak-blue, high effort, read-only sandbox | [report](reports/report-codex-daybreak-blue.md), [brief](reports/brief-review.md) |
| red team | `agy` on gemini-4-neon-medium | [report](reports/report-agy-neon.md), [brief](reports/brief-redteam.md) |

Codex's sandbox refused the SSH connection to the workstation, so its report rests on source reading; Neon ran its
checks there.

## Findings and verdicts

| Finding | Source | Verdict |
|---|---|---|
| The commutant upper bounds, called open, hold at every Case-1 alpha: an explicit frame with det(F^T F) = 256 \|alpha - k\|^4 \|alpha + k\|^4, a block argument on C_5, C_6, C_8, C_16 off the plane, and a constant plane frame | Neon | confirmed and reproduced in the record (`upper_bound`, 17 checks); statement 24 and A5-682 now prove C and H exactly, and the frame is credited to Neon |
| "Dimension at least 4 on the whole plane" fails at alpha = +-k (kernel 16, commutant 1) | Neon | confirmed; +-k are Case 2, and the statements read "the plane other than +-k" |
| Evenness of dim A cited to Lemma 9.9; Lemma 9.9 is the dimension bound, and evenness follows from Lemma 9.6 | Neon | confirmed on the page (the proof of Lemma 14.5 uses Lemma 9.9 as the bound); README statements 18 and 24, A5-671 and A5-683 now cite Lemma 9.6 |
| The adjugate system's solutions Z are not commutant elements; P Z is, where det G != 0 | Codex | confirmed; statement 24 says so, and the exact claims now rest on the explicit frames |
| `validate` did not require the common-kernel generator counts, J_k at (0, a), or J_k skew | Codex, Neon | confirmed; each has a `require` |
| Lemma 14.2 needs equal normalized products; b / \|alpha\| supplies them, and alpha = 0 is A = Ann a | Codex, Neon | confirmed; statement 24 and A5-683 say so |
| A5-667 still listed the zero-half points as open | Neon | confirmed; removed |
| Commit bodies d17456cff and ba57ec7a6 exceed 72 columns | Codex, Neon | boundary: the commits are pushed and force-push is denied; later commits wrap at 72 |
| The PR body omitted tool versions and the hosted-check result | Neon | confirmed; the body names them |
| Route for dim A = 0: graph of an isomorphism between 8-dimensional subspaces, one type-R witness per real component | Neon | recorded as a lead in the program note; untested |

## Advisor

The Advisor reviewed before the round and last, on the findings above and the fix commit a9dc30f4d. Its findings and
their resolution in the commit after it:

| Finding | Resolution |
|---|---|
| The J_k identities were checked on Singular's syzygy frame and the determinant on the explicit frame, with nothing tying the two | `upper_bound` checks L_y J_k F = 0 and the 31 identities on the explicit frame |
| A5-682 said H at every dim A = 4 point, while (0, a) had only its commutant dimension | `zero_half_type` runs the trace-form test there: commutant 4, traceless rank 3, negative definite |
| The review record had no inbound link | the transition README links it under "Reviews" |
| The `upper_bound` checks reproduce a reviewer computation and were not predicted | the README Predictions say so |
| The frame docstring named the red team, a reviewer breadcrumb in source | removed; the README and this record carry the credit |
| Only the perturbed-frame mutant covered the upper bound | the control with the identity in place of J_k keeps a 4-dimensional centralizer |
| The commutant-module syzygies needed the Z -> P Z bridge (also Codex) | statement 24 states it |

## Hosted Codex

The hosted round on 60eb9f851 posted two findings, both fixed in 8d1dbae1d: `validate` lacked `require` checks for
the two explicit-frame J_k fields (a validate mutant is now rejected), and the 31 per-unit symbolic checks ran serially
(they map through `parallel.ordered_map`).
