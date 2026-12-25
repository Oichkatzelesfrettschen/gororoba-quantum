# Review record: outcomes of the archive paragraphs with notation

Three readers read commit 9f9b0f9f5 with one brief of six claims on the new bullets of `docs/notes/topics/chatgpt-archive-verified-results.md`: GLM 5.3 (reasoning high) through
`vibe`, and Iceman and Nemotron 3.5 Lightning through `opencode` (each refused the effort "high" and ran at its default). The `agy` seat was empty: its quota returns on 2026-12-26. The
Advisor read commit e3736ad49. GLM's final report was read from its terminal.

| Finding | Reader | Verdict | Action |
|---|---|---|---|
| The dimension near 1 needs algebraic multiplicity, and the constant depends on P when P is not normal | Iceman, GLM | survives | both named in the bullet |
| "Fails for two matrices with spectral radius below 1 each, already for the numbers 0.9 and 0.9" mixes matrices and numbers | Iceman | survives | the sentence states the condition that is not enough and gives the example X = c = 0.9 |
| "Stable" is asymptotic: on the boundary solutions stay bounded or grow slowly | GLM | survives | "every solution tends to 0" |
| 23 of 26 counts paragraphs, not claims | GLM | survives | the sentence is replaced, see the control below |
| The recursion bullet fails for X = [[0.9, 1], [0, 0.9]], c = 0.05: the norm reaches 7.54 | Nemotron | refuted: the growth rate is 0.9525, so the solution tends to 0 after a transient | none |
| The eigenvalue count is refuted by P = 0.1 times the identity | Nemotron | refuted: no eigenvalue is near 1 there and the dimension is 0, which is what the bullet says | none |
| Most of the 331 and 381 labels come from a default rule on a paraphrase | Advisor | survives | 612 of the 801 rows were judged against their paragraphs by two readers; 133 of the 801 labels changed, 72 of them from vague to refuted, and the note carries the new numbers |
| The control paragraphs name the subjects, and this text by its selection does not | Advisor | survives | the note gives the return on 39 paragraphs of this text that earlier work had cited: 19 |
| Paragraphs with notation and no claim word were outside the screen | Advisor | survives: 5,352 paragraphs, 1.4 million characters | screened and judged in the same way, 330 claims |
| The quotation of the cube is a rewriting | Advisor | survives as a note: the source has 2 (p_0 Phi + Phi p_0), which is 4 p_0 Phi | none |

Checked by the session: each bullet by an exact computation, the quoted statements against their paragraphs, and every refuted, proved and open row of the readers by reading its reason.
