# Review record: anticommuting unit sets, two-term elements and differentials on the octonions

Pull request 1347, tier T2. `agy` on gemini-4-neon-low and `opencode` on subq-savant-1.4-free read ed7444948 on one brief
of six claims and re-derived the three proofs; both hold all six. Savant expanded the anticommutators of both lifts and
solved the odd superderivations by hand.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The tag [E] covers the classification of Z/2 gradings, which no script computes | Savant | survives | the classification carries [T] and a short argument in the text, with Elduque's Theorem 3.2 as comparison; [E] covers the rank |
| 2 | Step 7 does not show why both lifts occur | Savant | survives | the step names the elements of each span and the criterion that admits them |
| 3 | The proofs are written, while the note marks them [T] | Savant | boundary | [T] marks a written proof in this note; the statements have no Lean port |
| 4 | The skewness test fixes the dimension 8 | Savant | boundary | the function concerns O alone and calls the solver with 8 |
| 5 | The count at n = 8 comes from an exploratory run | Savant | boundary | the proof carries every n; the test covers n up to 7 |
| 6 | An empty equation list would break the solver | Savant | boundary | the product rule gives equations at every dimension from 2 on |
| 7 | Published sources for the three statements | both | answer | `agy` names an article of Elduque (1998) for the gradings, which this record has not opened; neither reader knows one for the count 2^(n-3) |
| 8 | The sign convention D(ab) = D(a) b - a D(b) and the trivial Z/2 grading lack a line | Advisor | survives | both stated in P5 |
| 9 | The settled statements sit under "Open items" | Advisor | survives | they have their own section |
| 10 | The pull-request body names no tier and an outdated premise | Advisor | survives | body corrected |
| 11 | The pre-change digests of the edited files need a pin search | Advisor | confirmation | five digests, six repositories, no hit |
| 12 | The equation rows of `graded_derivations` are built serially | hosted Codex | boundary | measured with six workers: 1.1 ms serial, 113 ms on the first pooled use and 2.9 ms with a warm pool, equal rows; a pool costs more than the whole loop |

The Advisor read 2bb2c6b37 last and found no failing step in the three proofs.

The one hosted Codex round read 6d3142ec0.

Findings: 12. Survives and fixed 5, boundary 5, answer 1, confirmation 1.
