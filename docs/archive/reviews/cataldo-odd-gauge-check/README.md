# Odd-mode gauge map check: adversarial review and reconciliation

Owner direction of 2026-12-09: red-team the item-3 closure of the Cataldo successor row with agy on Gemini 4 Neon at
medium, reconcile the differences with the Advisor, then implement.

## Red team before the record (agy `gemini-4-neon-medium`, read-only, on origin/main 2e0aca6e2)

The brief named four claims of odd-throat-gauge.md with falsifiers: the comoving constraint (C1), the gauge shift of
X'(0) (C2), the absence of missed regular modes (C3), and the closure form against the plan step's acceptance (C4).
agy changed no tracked file.

| Finding | Severity (agy) | Reconciliation (Advisor, then this record) |
|---|---|---|
| The derivation transforms kinematics only. A gauge shift maps solutions to solutions only for a law posed on Lagrangian quantities, and an Eulerian stiffness law picks up -(2 C y / r^5) xi and a tangential residual | blocking | accepted as a missing scope statement, not a refutation: generic_reduction poses the law at fixed comoving y, which is Lagrangian for s != 0. The scope is stated first in odd-gauge-check.md, and the Eulerian law is its known-bad control (G3) |
| The note is neither a predictions-first record nor a stop report, so it does not meet the step's acceptance | blocking | accepted: odd-gauge-check.md is the predictions-first record |
| The non-comoving G^t_y and the invariant I0 = X'(0) + 2 delta u^y(0) / (s u^t(0)) are unverified in code; agy's own linearization drops h and gives I0 = 0 | important | accepted as the core of the record (G4); the pole coefficient was derived independently through the gauge map, and the h independence is cited as agy's derivation and then checked |
| Parity pairing and outer decay under the gauge map are omitted, and the constant of the time map shifts n | important | accepted: stated in the corrections of odd-gauge-check.md, with n entering the reduction only through its derivative (G5) |
| The throat series is printed as exact; n0''(0) = 1/2 drives two terms; s != 0 is assumed silently | minor | accepted: corrected in odd-gauge-check.md (G6), since odd-throat-gauge.md keeps its bytes under a plan receipt digest |

Recommendation of agy for C4, adopted: a predictions-first record with the non-comoving system on the omega = 3
background, the Lagrangian law and an Eulerian mutant, predicting a zero Lagrangian residual, the I0 constraint and a
nonzero Eulerian residual.

## Advisor reconciliation

- Confirmed in generic_reduction: the mode metric and the fluid tensor are diagonal, and the law reads
  kpr1 = alpha krho1 + px X. The solver's law is therefore Lagrangian, and an Eulerian law is a different model.
- The off-diagonal Einstein tensor needs a known-good control: at h = 0 it must reproduce einstein_mixed (G1).
- Each prediction is derived before it is committed, and agy's derivations count as a second derivation.
- agy's report carried local worktree paths, which this record leaves out.

## Outcome

[odd-gauge-check.md](../../../evidence/cataldo-stability-continuation/odd-gauge-check.md): predictions G1 to G6
committed in f3dcfb5ca; every prediction passes on the first run.

## Local review of PR 1200 (codex daybreak-blue medium, agy Neon medium, one brief, head d189352ad)

Both confirmed:
- the predictions in f3dcfb5ca are unchanged since;
- the JSON replays byte for byte;
- the receipt digests match;
- the plan tracker, ruff and mypy pass;
- the diff carries no private paths.

agy also checked the tensors symbolically. u.u = -1, chi.chi = 1 and u.chi = 0 hold to first order. G2 exercises h, and it fails when the sign of h in the time gauge is flipped.

| Finding | Reviewer | Disposition |
|---|---|---|
| G4 proves a throat invariant for s != 0, not global equivalence: the decay of xi, the two-ended lapse constant of the time map and s = 0 are not handled | codex (blocking) | fixed by narrowing. The solver's X is the gauge-invariant Lagrangian radius perturbation, and both of its boundary conditions sit on it. The lapse enters only through n'. s = 0 is outside item 3. See odd-gauge-check.md, "Review corrections" |
| Time-map sign: removing h_c needs T' = -h_c e^(-2 n0), and n shifts by -s T | agy | fixed in "Review corrections"; the pre-run text keeps its bytes |
| G5 passes by construction | agy | accepted: the statement rests on the reduction's own check and on G2 at constant T |
| s != 0 missing where the conclusion is stated; the decay conditions of X_c and n_c differ | agy | fixed by the same narrowing |
| G1 omits G^1_0 and G^3_3 | codex | fixed: G1 checks six components, all true on the rerun |
| Independent symbolic loops run serially | codex, agy | fixed after the Advisor's check that the first fix left the Christoffel symbols, residual components and G3 reductions serial: all of them run through ordered_map, and the rerun keeps every value |
| The plan's next_action still lists the closed items | agy | fixed |
| n0' series printed with O(y^5) against O(y^4) in the JSON | agy | noted in "Review corrections" |

## Advisor (last)

- Found the first loop fix partial and the PR body stale; both are fixed.
- Asked for a recorded key behind the gauge invariance of dR (`lagrangian_radius_perturbation` = 0 in G3).
- Asked for a reading of the solver's odd-sector boundary conditions; the parity ghost point and the compactified grid
  are cited in "Review corrections".
- The remaining dispositions check out against the JSON and `time_gauge`.

## Hosted Codex round (one round, head b9e454688)

| Finding | Disposition |
|---|---|
| The inverse-metric and mixed-Ricci first-order truncations still run serially through applyfunc (P1) | fixed in 3f9e5dff7: both run through ordered_map, and the rerun writes identical bytes |
