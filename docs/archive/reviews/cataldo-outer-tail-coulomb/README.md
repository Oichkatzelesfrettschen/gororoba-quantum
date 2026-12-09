# Outer tail of the Cataldo stiffness law in the areal variable (PR 1195): local review

The standing reviewer pair read one brief at head a7aead9f1: codex `gpt-daybreak-blue-latest` at medium, and agy
`gemini-4-neon-medium` as red team. Neither changed a file.
- Both confirmed the change of variable, the Coulomb identity, lambda = -(2/3) kappa, and R1 / R0 = 1.2092.
- agy simplified alpha symbolically from the solver's reduction.

The fixes landed in dac74ff5f and the head that carries this record. The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| The Gamma function 0.049 from a pole is Gamma(1/2 - mu - lambda) in the denominator, so it gives B / A a zero at kappa = -0.0733, not a pole. The series of g converges out to |kappa| = 4.43, and only ln g has radius 0.0733 | codex, agy | fixed: the note states the ratio (DLMF 13.14.33), the zero and both radii, and corrects the reading of step 2 of threshold-expansion.md |
| The tracked rows reach |kappa| = 0.140 at C = 7/2 (Re(s^2) = -0.0590), not 0.07 | codex | fixed: agy's 0.07 divides 281 by 4000, while 281 is k sqrt(alpha_inf) l_out at l_out = 2000; the row's own s^2 gives 0.140. The note also gives 0.253 at C = 4 and 0.745 at C = 10 |
| "First non-analytic correction from b4" omits b3 against the Coulomb-distorted solution and b3 at second order, which enter at the same order kappa^2 ln kappa | codex, agy | fixed: the note names all three. agy's coefficient (-1.007 + 0.616 + 0.904 = +0.514 at C*) is quoted as the reviewer's derivation, unverified, and is the first item of the next check |
| "Converges only for rho above about 2" goes beyond four fitted coefficients | codex, agy | fixed: the three ratios are quoted, and the metric singularity at rho = -4/3 bounds the radius by 4/3 |
| "Exactly Coulomb" is stronger than a 90-digit fit | agy | fixed: `sympy.simplify` returns 0 for alpha minus (1/3)(1 + 1/(3r))^2 on three closures, so the energy term is symbolic, and V_r stays fitted |
| At dac74ff5f: |kappa| = 0.140 is the top of the compared rows, not of the tracked branch (0.745 at C = 10); the alpha_r cell still read "below 1e-38" against fitted 1/rho^4 terms of 4e-30; the DLMF citation came from a reviewer's report; the successor step id exists only if PR 1194 merges; the bound "by 4/3" had no direction; the pull-request body was stale; the note tested nothing past first order | Advisor | fixed: the range runs to 0.745, the cell cites the symbolic identity, the connection formula is checked with mpmath, the check is named without the step id, the 4/3 sentence is dropped, the body is rewritten, the b4 term is checked on paper, and a post-hoc Wigner-ratio check is added with its predictions committed first |
