# Review of the scalar-mutation record (pull request 1057)

Two local rounds read the record, with pull request 160 of gororoba-math (the Lean module `ScalarMutation.lean`) as
companion. Both rounds read the heads cb2387c73 (this repository) and 385034e74 (gororoba-math). The first round ran
codex on gpt-daybreak-blue and agy on gemini-3.8-flash-high as red team. The second round ran codex on gpt-daybreak-blue
at high effort and agy on gemini-4-neon-medium as reviewer and red team on one brief. Every reviewer ran read-only
and computed nothing; the orchestrator ran every check on the compute workstation. Raw reports stay in the sessions'
ignored files. The Advisor reviews last ([Advisor](#advisor)).

The fixes land in b392e82a3 (validation, mod-p separation, narrowed invariance), 164b4fb8c (Lean citation), 988817391,
405303826, 28257b798 and 1edae2b71 (predictions M10 to M19, each committed ahead of the producer commit that tests them; the runs themselves are not in git, so the order of M16 to M19 against the runs between them is documented by the author) and 08cf8cd41 (the producer,
README and ledger rows A5-690 to A5-694) and 6692fefee (the Lean citation at 04a9584c).

## First round

| Reviewer | Finding | Disposition |
|---|---|---|
| codex | Statement 2 omits t != 0 (at t = 0, e_1 has nullity 30) | Fixed in b392e82a3 |
| codex | `validate()` accepts a record with a missing row | Fixed in b392e82a3: exact key sets, recomputed predictions |
| codex | The kernel-bundle conclusion reaches structures built from more of the product | Fixed in b392e82a3: narrowed to the real kernel bundles and projector transport |
| codex | The universal trace formula needs its cross-term argument | Fixed in b392e82a3: the XOR displacement argument |
| codex | The prediction chronology is self-attested | Fixed in b392e82a3 (stated as documented) and by the separate commits of M10 to M19 |
| codex | 1 + (c/q) e_1 separates the B_s modulo p up to s^2 | Adopted as M9 and row A5-689 (b392e82a3) |
| codex | Principal isotopes and a cross-product twist as comparison families | Resolved in 08cf8cd41: statement 8 (A5-694) and statement 6 (A5-691) |
| agy Flash | Validator and self-test controls without mutants; a test fixture without the full schema | Fixed in b392e82a3 |
| agy Flash | The second-order forms of A5-681 do not scale | Refuted in 08cf8cd41: L^(t)_x = t D_t^-1 L_x D_t^-1 and the Moore-Penrose identity make them scale by t (statement 3, A5-693) |
| agy Flash | A symmetric T = diag(2, 1, ...) on the antisymmetric part drops the nullity of e_1 + e_10 | Refuted in 08cf8cd41: every definite symmetric Q keeps every real zero product (statement 5, A5-690, 22 operands for two Q) |
| agy Flash | A5-688 carries a hypothesis inside a certified row | Fixed in b392e82a3: the mod-p statement moved to A5-689 |

## Second round

| Reviewer | Finding | Disposition |
|---|---|---|
| codex, agy Neon | The complex kernel map listed as a separator, though its operands e_i + i e_j are pure | Fixed in 08cf8cd41: pure complex nullities are invariant (statement 2) |
| codex | The Fez visibilities listed as a separator; the ideal selector contrast is N/16 with N a real nullity | Fixed in 08cf8cd41: listed as invariant |
| agy Neon | The falsifier of A5-685 is wrong at t = -1, where 1 + i e_1 has nullity 16 | Fixed in 08cf8cd41: nullity 1 + 15 [t^2 = 1], prediction M13 held |
| codex, agy Neon | The isomorphism iff is not formalized; `phi 1 = 1` and characteristic zero are stronger than needed | Fixed in gororoba-math 7b76e6c and 04a9584c (`Tower.exists_mutMul_equiv_iff`) |
| codex | The Lean citation says the module proves statement 3 wholesale | Fixed in 6692fefee: statement 3 is proved as the entrywise identity, the commutant consequences by linear algebra |
| codex, agy Neon | Two self-test controls without mutants; e_1 + i e_2 not pinned at nullity 16 | Fixed in b392e82a3 and 08cf8cd41 (eleven controls, nullity 16 at every t) |
| agy Neon | OPERANDS holds e_1 + e_10 twice | Fixed in 08cf8cd41: 22 distinct operands |
| agy Neon (red team) | A family x <>_Q y with Q symmetric positive keeps the real zero products and breaks the compression scaling | Confirmed and extended in 08cf8cd41 (statement 5, A5-690): the kernels hold for two diagonal Q (and for a dense random positive Q in the final check); the pencil is the A_5 pencil when Q acts as the identity on the kernel (M10 (b) failed for such a Q) and changes otherwise (M16 held, commutant 4 to 1); the indefinite Q = -1 on e_10 moves the kernels of 1 + e_1 and e_1 + e_10, while a dense indefinite Q need not |
| orchestrator | Neon's nonisomorphism argument read one Gram spectrum, which an isomorphism need not preserve | Corrected in 08cf8cd41: an isomorphism is orthogonal, so the unit Gram-trace function is invariant, constant on B_t and not on <>_Q |
| agy Neon | L^(t)_x = t D_t^-1 L_x D_t^-1 for pure x, so the Schur complements scale | Confirmed in 08cf8cd41 (A5-693), with the Moore-Penrose identity proved and checked at VB |
| agy Neon | Der(B_t) = Der(A_5) for t != 0 | Confirmed: the halves argument and an exact system of nullity 14 at t = 1, 1/2 and stacked (M20, row A5-695) |
| agy Neon | Associator ranks, the left-table census and the null-slice relations separate the B_t | Open hypotheses for those records' own checks |
| codex | The worktree head differs from the pull-request head | Refuted: later commits of the session that owned the branch, after the review head |
| codex (gororoba-math round) | Bilinear-span rigidity: the zero tensors span the 961-dimensional kernel of x (x) y -> (xy, yx), so scalar mutation is the complete family | Refuted in 08cf8cd41: the span is 868 (A5-692), bounded by Lemma 9.5, B and the cross product, and reached by a rank modulo 32009; the definite twists refute the completeness |

## Hosted review

| Reviewer | Finding | Disposition |
|---|---|---|
| Codex (hosted, 8740bb76) | `q_pencil_item` computes its 31 independent compressions serially in the parent process | Fixed in the commit that records this row: a module-level worker through `parallel.ordered_map`; `--check` still reproduces `result.json` byte for byte |

## Final check

A read-only agent following the skill verify-claims-and-review-work re-ran the record on the compute workstation at
4dc9fb2de and checked claims 1 to 9 of its brief: nine confirmed, one refuted as worded, one unproven. The refuted
wording ("the pencil changes only when Q moves the kernel") and the unproven chronology phrase are corrected in the
commit that records this check, with the dependent case of the statement-5 argument, the inclusion
ker L_x within ker L^Q_x and the stale head sentence of the machine-proof citation. It confirmed independently the
twist nullity 1 at two primes, the span rank 868 from a different sample at two primes, the 93 independent forms, the
Moore-Penrose conditions, the isotope unit and the HELD table.

## Advisor

The Advisor reviewed last, after the final check, with every finding and its disposition. Its verdicts:

- Confirmed against the runs and diffs: every "Fixed" and "Refuted" row above, rows A5-690 to A5-694, the t = -1
  nullity, the iff of gororoba-math 04a9584c and the green `ci/check.sh` at that commit.
- Confirmed then on reviewer reports only: the Fez selector contrast N/16. The orchestrator has since read
  `gororoba_quantum/pathion_kernel_map.py` (module docstring: the ideal selector contrast is N/16, N the real nullity).
- Not accepted: the instance Q = I + 4 v v^T / B(v, v) that statement 5 cited from the final check's scratch run;
  statement 5 keeps the identity K^T L^Q_w K = (Q K)^T L_w K and drops the instance.
- Blocking items and their resolution: main merged into the branch (no rebase, no ledger id collision); briefs added
  beside this record; the normal-form and isotope loops moved onto the process pool; the attribution to Elduque,
  Kamiya and Okubo read and cited by section (Section 5, page 12, after Albert and McCrimmon); Der(B_t) = Der(A_5)
  decided by an exact system under a prediction committed first (M20 held, row A5-695); the hosted checks read on
  the final head before the Codex request; the citation moved to ff5c5bc11, the merge commit of gororoba-math pull request 160 (62097f033), before
  the hosted review of this pull request.
- Recorded for the owner: four prediction commits (988817391, 405303826, 28257b798, 1edae2b71) carry commit bodies
  longer than 72 columns; they are pushed and stay as they are.

Briefs: [first round](brief-round1.md), [first-round red team](brief-round1-redteam.md),
[second round](brief-round2.md), [final check](brief-final-check.md).
