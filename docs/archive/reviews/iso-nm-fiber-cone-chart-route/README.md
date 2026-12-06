# Étale chart route for the Iso -> N- fiber-cone clause (PR 1172, MATH-340): local review

The owner chose the reviewers on 2026-12-05: codex and agy on Gemini 4 Hydrogen high, on one brief and one fixed head.
The Advisor read last. Both reviewers worked read-only, ran no computation (the brief kept the review host free of
jobs), and found the route sound on paper; neither found a gap in steps 1 to 3.

| Report | Head read | Mode |
|---|---|---|
| [codex](codex.md) | 66d157930 | review; git, file and PR reads; MCP servers off except arXiv and zbMATH |
| [agy Hydrogen high](agy-gemini-4-hydrogen-high.md) | 66d157930 | review; git and file reads |

| Finding | Reviewer | Disposition |
|---|---|---|
| Step 4 pins the sign of the induced map against the degree-sign automorphism; column 1 (single coefficient i/524288) is a witness; the exact restriction check is the cheapest replay | codex, agy | fixed in 1a83a1574 and 75c1d2b2b: step 6 states the sign, conditional on the unrun restriction identity; the limits list the check, with the class caveat for the J-reduced stored H_j |
| Step 4 cites the definitions of h_j and H_j but not the checks that bind them to the producers | codex | fixed in 75c1d2b2b: step 4 cites part B and the A5-743 `header_binding` and `schur` counts |
| I is defined in the local ring but used on all of A^15; write the extended ideal | codex, agy | fixed in 1a83a1574: I_10(C) names the global ideal, step 2 writes Phi_H^*(I) O'_H |
| Step 2 identifies the slice ideal of Y without citing A5-744 | codex, agy | fixed in 1a83a1574 |
| The note has no inbound link (AGENTS.md, Documents) | codex, agy | fixed in 1a83a1574: theorem.md part L' links it |
| The README of the induced-map record says no Lean lemma states Pfaffian Cauchy-Binet | codex | fixed in 1a83a1574 and 75c1d2b2b: it names `Matrix.pfaffianAux_mul_mul_eq_sum` and the Lean class forms of U2 and U3 |
| Steps 4 and 5 rest on Pfaffian Cauchy-Binet and U1, which have no Lean proof | agy | refuted in part: `PfaffianMinorSum.lean` (sha256 442dc0ab0ebd60b688d4e933da99f65cacc86a99b47cc91edb48c301f4aeb8fe at gororoba-math c490cb756) and `PfaffianSchurClasses.lean` on gororoba-math main state minor summation and the U2 and U3 class forms; their instantiation on the retained frames stays a paper step, as the note now says |
| B u (a, b, c, d) must read as an ordered list | agy | fixed in 1a83a1574 |
| (PF_q) O_W = I_W uses Pf(B)(0) = 32 and U1; Rocq PRs 187 and 189 work in Z[i][s, v], not O_W | agy | boundary: stated in the note's limits (the instantiation in the actual local ring is a separate check) |
| Conjectures: the same charts and frame carry W8 -> N-; an exact lift and A_K independence pin the W8 sign; W8 header column 2 and Iso column 7 share the quadruple (2, 4, 6, 7) and should commute with restriction | codex, agy | recorded as hypotheses, not run |
| Step 6 claimed the sign outright; the README sentence on U2 called a machine-checked step a paper step; the record lived only in scratch | Advisor | fixed in 75c1d2b2b and in this record |

Validation: the change is Markdown only. The exact restriction check of step 4 has not run; it belongs on the compute
workstation.
