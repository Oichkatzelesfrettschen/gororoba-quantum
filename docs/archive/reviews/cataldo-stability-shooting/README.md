# Review of gororoba-quantum PR 1167: shooting replay of the stiffness-10 pair and the curved-space QI setup

Head under review: 2ba1e83be. Reviewers, chosen by the owner: codex (gpt-daybreak-blue, high), grok, and agy
(gemini-4-neon-medium), on one brief (`brief.md`); the Advisor reviews last. Reports, redacted of local paths and
host names: `review-codex.md`, `review-grok.md`, `review-agy.md`. Fixes land in 5e97fdbd5 (script and tests) and
cfc483bba (note and retained record).

## Findings and their disposition

1. The angular-equation residual does not test the eigenvalue or the assembled mode (agy, grok, codex). Confirmed:
   by the contracted Bianchi identity it vanishes for any local solution at any s^2, and agy's constant-output
   `mode()` passed it. **Fixed in 5e97fdbd5**: `_Shooting.mode` returns the value and derivative jumps at the
   match; `validate()` requires both small at the mode and a derivative jump above 1e-2 at s^2 + 0.01 (measured
   2.3e-9 and 0.103). Codex's doubled-inward-scale mutant now reads a value jump of 1.0 (measured). The jump check
   found that the isotropic control had been assembled at l_out = 200, where its fast decay loses digits; the
   control now uses its own outer radius and its own root. The note and docstrings describe the angular residual
   as a reduction check.
2. Winding counts lack a sampling check (codex). **Fixed in 5e97fdbd5**: each count repeats at doubled sampling and
   `validate()` requires agreement, a largest phase step below 1 rad and a normalized |W| above 0.05 on the
   circle (measured counts [1, 1], [0, 0], [0, 0]; steps 0.075 to 0.39; floor 0.375). agy and grok measured the
   same counts at 400 to 6000 points.
3. No refinement of the integrator (codex). **Fixed in 5e97fdbd5**: halved step, match at l = 8 and 12 and a
   doubled throat mesh move the root by at most 5.9e-9; `validate()` gates 1e-6. Prediction before the run:
   below 1e-6.
4. The linear start bias is asserted, not measured (codex). **Fixed in 5e97fdbd5**: the ratio of the shifts at
   y0 = 1e-3 and 1e-4 is 10.107 against 999/99 = 10.091 for an exact linear bias; `validate()` gates 0.2.
5. No durable numerical artifact (codex). **Fixed in cfc483bba**: `docs/evidence/cataldo-stability-shooting/
   shooting.json` retains the shooting section of the validated record.
6. "No energy functional generates" the stiffness law is unsupported (codex, grok, agy). **Fixed in cfc483bba**:
   the note states the spectral fact (no positive-definite inner product that normalizes the modes makes the
   operator self-adjoint) and leaves the attribution to the law, the domain or the boundary form to an open
   formal-adjoint calculation.
7. The free-fall Gaussian ratio 3.69e76 used the Lorentzian-averaged density (agy). Confirmed: the Gaussian
   average of the boosted density lies 5.79e-6 below the throat value (recomputed by the session with the
   ledger's density and proper-time map). **Fixed in cfc483bba**: 3.71e76.
8. "The assumptions hold with a margin of about 1e4" covers only R_max t_0^2 (codex, grok, agy); the
   renormalization constants a and b enter the R'' term. **Fixed in cfc483bba**: the margin names its condition,
   the derivative terms are called a scale estimate with |a|, |b| of order one, and the causal-diamond supremum,
   global hyperbolicity and the non-compact Gaussian stay open.
9. Throat-start shift quoted as 2e-4 for the C = 10 paragraph (agy). Confirmed: 1.8e-4 is the isotropic shift and
   3.9e-4 the C = 10 shift. **Fixed in cfc483bba**.
10. Chebyshev wording assigns a cause (codex, grok). **Fixed in cfc483bba**: "does not resolve the pair at the
    tested orders"; the cause stays a hypothesis.
11. `stiff10_spread` measured distance from the first root, not the diameter (agy). **Fixed in 5e97fdbd5**
    (diameter, unchanged at 3.5e-6).
12. Outer condition sensitivity at short l_out (grok: dirichlet at l_out = 80 moves s^2 by 4.7e-4). **Boundary:**
    the replay uses l_out >= 200, where |X|/peak = 0.03 and both conditions agree to 3e-8; the note states the
    tested radii.

## Conjectures carried forward (hypotheses, not run)

- A four-term throat series (a4 y^4) removes the O(y0) bias, so one start suffices (agy).
- The C = 4, 6 and 10 candidates lie on one overstable branch from the negative real axis above C = 3.277;
  continuation of `shooting_root` in C decides it (agy, grok).
- A variable regular at the throat (the metric perturbation d mu, or X'/y) gives an integrable weight for the
  variational bound (agy).
- The far decay rate approaches Re(s)/sqrt(3) from above; the collocation distance keeps falling past 0.060 at
  n = 2401 (grok).
