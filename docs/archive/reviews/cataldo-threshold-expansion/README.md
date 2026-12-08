# Threshold expansion of the Cataldo stiffness pair (PR 1187): local review

The standing reviewer pair read one brief at head 0c3e48f12: codex `gpt-daybreak-blue-latest` at medium, and agy
`gemini-4-neon-medium` as red team. Neither changed a file.
- agy reran the arithmetic in Python on the compute workstation.
- codex worked by reading; its remote check stopped at an ssh configuration error before connecting.

Both confirmed:
- the pure-tail ratio B / A = Gamma(-mu) kappa^(2 mu) / (Gamma(mu) 2^(2 mu));
- the flux sign and the branch phase e^(i pi mu);
- that the predictions commit 39c9d0663 is untouched and that the test 2 miss is reported as a miss.

The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| The implicit function theorem cannot run on the closed sheet: kappa^(2 mu) takes different phases on the two lips of s^2 < 0, and K < 0 gives no root while K > 0 gives two | codex, agy | fixed: step 4 runs the argument on each half-sheet continuation F+ and F- and states which lip each root must lie on |
| A finite slope of the tracked root does not establish dQ/ds^2 != 0; using the tracked branch's slope is circular, and dQ/dC != 0 is a separate condition | codex, agy | fixed: H1 and H2 are listed as hypotheses; H1 is marked as not measured independently, and H2 as supported only to odd order by the sign change |
| The complex-side norms -4.0732 and -4.0815 are box norms (outer flux / Im(s^2)), and the whole-line regularized norm of a decaying complex mode is zero; continuity through C* is not shown | codex, agy | fixed: step 5 states the wave-zone order of limits 1/k << L << 1/Re(kappa); a negative threshold norm is hypothesis H4; test 1 is read as the real-root norm only |
| The order-kappa factor of B / A is a scaling estimate, not a bounded remainder | codex | fixed: step 2 labels it an assumption (part of H3) and names the Whittaker and Volterra routes to a bound |
| R1 / R0 = 1.19, read through cot(pi mu), needs alpha_1 sqrt(alpha_inf) = 7.7; the same factor doubles the real-side term at 16/5, so "the term closes the gap" in test 3 is not robust; the Whittaker Gamma function has a pole 0.049 from 1/2 - mu | agy | fixed: test 3 now claims only the 1e-6 continuation of the Re(s^2) curve, gives the misses with the leading and the corrected term as post-hoc variants, and states that the term's size is unresolved |
| The Re(s^2) shift K cos(pi mu) |sigma|^mu reaches 1.0e-7 at 3.35 and 1.6e-6 at 7/2, not "at most 1e-9" | codex, agy | fixed: a table gives the shift row by row |
| dmu/dC is -0.0046, not -0.0023; Delta k over the last three rows is 0.0331, not 0.045; R at 7/2 rounds to 0.01438; the crossing difference is 1.4e-7 unrounded; the Re(s) ratio is 1.994 and 1.999 for the two rejected 82/25 points | codex, agy | fixed: an erratum follows the results table and the prediction text keeps its committed bytes; the other values are corrected |
| The explanation of the missed criterion fits its coefficient after the miss | codex | fixed: called a consistency fit, not a prediction |
| At fb3ab8669: the test 3 post-hoc misses combined two variants under one label; Delta k was called relative; the prediction text still called dQ/ds^2 measured; the Whittaker coefficient needs no evaluation of W; H1 has support from the secant to the real root (-0.26448) that does not use the tracked pair; the tail fit and test arithmetic are session computations | Advisor | fixed: each variant is reported alone and combined; the erratum supersedes the two prediction sentences, keeping their bytes; the Whittaker item moved out of route (b); the secant is added to H1; the evidence class and the three-term fit are stated |

After the Codex round on faec7db98, the closed-form order-kappa coefficient was added, and its hosted round read
0710e7a2f.

| Finding | Reviewer | Disposition |
|---|---|---|
| In the first-order variation, the F_IK term rescales the whole decaying solution and cancels from B / A; only F_KK = 0 survives, so the constant 1/l^3 term contributes nothing at order kappa (a translated tail confirms it) | Codex (hosted) | fixed: alpha_1b removed |
| Proper distance l = r + (1/3) ln r + const puts (2 V_inf / 3) ln(l) / l^3 in the tail, so a power-only expansion misses a term at the order computed | Codex (hosted) | fixed: the log term gives alpha_1L = (pi / 3) tan(pi mu) through F'(-1); with the Whittaker part, R1 / R0 = 1.210 against the fitted 1.19, with no free parameter |
