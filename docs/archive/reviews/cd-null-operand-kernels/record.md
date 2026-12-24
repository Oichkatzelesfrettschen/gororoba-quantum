# Review record: kernels of idempotents and square-zero elements

Two readers read commit 9a05ea802 with one brief of seven claims: GLM 5.3 (reasoning high) and Mistral 5 Flash (reasoning max),
both through `vibe` in a git worktree. Each run was stopped at about 12 minutes by the life of the sign-in token and asked for its
report. GLM recomputed claims 1, 2, 3 and 5 with programs of its own. Mistral checked the proofs by hand, and its program did
not finish.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| Statement 4, n = 4: the real-type idempotents have real dimension D - 2 in a variety of complex dimension D - 2, so they are not dense | GLM | refuted for the Zariski topology, which is the one semicontinuity uses: a polynomial that vanishes on the real points of the quadric vanishes on it. The text named no topology | the n = 4 case now rests on the four kernel vectors x* y, y = 1, e_8, (a, 0), (b, 0) |
| Statement 4, n = 4: Corollary 7.3 of arXiv 0905.2987 gives the multiplicity 8 on the family (a, b), a and b imaginary and independent, and states no minimum over A_4 | Mistral | survives; the reduction to that family was missing | the citation is gone, for the same reason |
| Statement 2: L_u (L_c + L_y) L_u needs e_h in the nucleus | Mistral | refuted: it uses J^2 = -I and L_y J = -J L_y alone, and GLM checked it exactly over Q at levels 4 and 5 | none |
| Row A5-791 reads as if x* and x* e_h spanned the kernel at n = 3 and 4 | GLM | survives | the row states the kernel by level |
| Conjecture: ker L is O(-2)^4 at n = 4 | GLM | refuted: 2 linear sections, not 4 | statement 7 gives O(-2)^2 + O(-3)^2 |
| The float search for dimension 20 has no retained artifact | Mistral | holds as the README says; the sentence stays marked exploratory and outside the record | none |
| Conjecture: the nullity of c + y is half the multiplicity of N(y) at every complex y | both | open; GLM's 350 samples at n = 4 and 5 agree. The eigenvalues r i and -r i of L_y have equal multiplicity since J anticommutes with L_y, so it holds where L_y is diagonalizable at them | none |
| Alternator dimension 20 in A_5 | both | open; neither reader has an argument or an element | none |
