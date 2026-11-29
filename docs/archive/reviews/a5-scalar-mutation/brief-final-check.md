# Brief of the final check (verify-claims-and-review-work agent)

Scrubbed copy: local paths are repository-relative, and the paths of the shared instruction files are named by role.

# Brief: final claim verification of the scalar-mutation pull requests

Read first: the workspace `AGENTS.md`, then AGENTS.md. Load the skill `verify-claims-and-review-work` and follow it.

Constraints (owner, verbatim from the workspace rules): "light reads and git only" on this build host; computation runs on
the compute workstation through `the compute workstation`. Change no tracked file anywhere; never commit, push, stash, submit to a
provider or start a cloud resource; spawn no subagents.

Material (fixed heads): gororoba-quantum branch a5-scalar-mutation at 4dc9fb2de (worktree the gororoba-quantum worktree; diff with
`git -C the gororoba-quantum worktree diff origin/main...4dc9fb2de`), gororoba-math branch scalar-mutation-annihilators at 3da5213fc (worktree the gororoba-math worktree).
On the workstation, make your own scratch clone: `the compute workstation`.
Python there: `a scratch path -B -W error`. Keep each
computation under 10 minutes.

## Claims (each is a claim; justify or falsify it)

1. `scripts/a5_scalar_mutation.py --check docs/evidence/a5-scalar-mutation/result.json` reproduces the record byte for byte, and `--self-test` passes in normal and -O mode with 11 controls each failing on its mutant. Falsifier: a mismatch, or a control that passes on its mutant.
2. README statement 5 / ledger A5-690: for symmetric definite Q, x <>_Q y keeps every real zero product of A_5; the pencil changes only when Q moves the kernel; an indefinite Q moves kernels; unit Gram traces 2 + sum d_k^2 - d_i^2 rule out every B_t. Check the written proof step by step and the computed rows.
3. Statement 6 / A5-691: the twist system has nullity 1 mod 32009 and so only scalar solutions over Q. Check the equation encoding in `twist_rows`.
4. Statement 7 / A5-692: the zero-pair span has dimension exactly 868. Upper bound: Lemma 9.5 (gororoba-math `Tower.re_halves_eq_zero_of_mk_mul_eq_zero` in lean/GororobaMath/CayleyDickson/ScaledPairAnnihilator.lean) plus B and the cross product, 93 independent forms (`known_annihilator_rank`); lower bound: rank 868 mod p. Also check the stated consequence for bilinear maps. Falsifier: a counting error (e.g. the forms are not independent, or the bound is not 961 - 93), or a zero pair touching e_0 or e_16.
5. Statement 3 additions / A5-693: L^(t)_x = t D_t^-1 L_x D_t^-1 for pure x; (L^(t)_x)^+ = t^-1 D_t L_x^+ D_t at a pure base point; the A5-681 forms scale by t. Check the Moore-Penrose argument.
6. Statement 8 / A5-694: the isotope (x e_1)(e_2 y) has two-sided unit -e_3 and is not quadratic; "isomorphic to no B_t" follows.
7. The README section "What the program's records determine" and rows A5-684 to A5-694 claim no more than their support, and the separator list is correct (pure complex nullities and the ideal Fez contrast N/16 invariant).
8. predictions.md: M10 to M19 entered git in commits before the producer commit 08cf8cd41 that tests them (check with git log), and the HELD table in the producer matches the outcomes the file states.
9. The two review records (quantum docs/archive/reviews/a5-scalar-mutation/README.md, math docs/archive/reviews/scalar-mutation/record.md) give each finding a disposition that the cited commit actually carries.

Report ranked by consequence, each item marked confirmed, likely, unproven or refuted, with file:line or a command and its output. Under 150 lines, as your final message. First line: `STATUS: <n> confirmed, <n> refuted, <n> unproven`.
