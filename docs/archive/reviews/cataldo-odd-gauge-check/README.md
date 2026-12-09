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
