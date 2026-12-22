# Review record: anticommuting unit sets, two-term elements and differentials on the octonions

Pull request 1347, tier T2. `agy` on gemini-4-neon-low and `opencode` on subq-savant-1.4-free read ed7444948 on one brief
of six claims and re-derived the three proofs; both hold all six. Savant expanded the anticommutators of both lifts and
solved the odd superderivations by hand.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The tag [E] covers the classification of Z/2 gradings, which no script computes | Savant | survives | the classification carries [T] and Elduque's Theorem 3.2, read on the page of the 2009 notes; [E] covers the rank |
| 2 | Step 7 does not show why both lifts occur | Savant | survives | the step names the elements of each span and the criterion that admits them |
| 3 | The proofs are written, while the note marks them [T] | Savant | boundary | [T] marks a written proof in this note; the Lean port is open work of the workspace pool |
| 4 | The skewness test fixes the dimension 8 | Savant | boundary | the function concerns O alone and calls the solver with 8 |
| 5 | The count at n = 8 comes from an exploratory run | Savant | boundary | the proof carries every n; the test covers n up to 7 |
| 6 | An empty equation list would break the solver | Savant | boundary | the product rule gives equations at every dimension from 2 on |
| 7 | Published sources for the three statements | both | answer | `agy` names an article of Elduque (1998) for the gradings, which this record has not opened; neither reader knows one for the count 2^(n-3) |

Findings: 7. Survives and fixed 2, boundary 4, answer 1.
