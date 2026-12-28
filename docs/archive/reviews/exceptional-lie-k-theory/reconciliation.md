# Review of the exceptional Lie group K-theory record

Change: `docs/evidence/exceptional-lie-k-theory/` (README, script, record), pull request 1441, tier T2.

The brief stated five claims, each with a falsifier: the `Q_1` homology is computed correctly; the `d_5` step is
legitimate; every map `G_2 -> U` has even winding on a long-root `SU(2)`; the README claims no more than the script and the
cited theorems carry; the binomial statement holds as written. After the first round the second reader's brief asked it to
derive the inputs from the Steenrod relations.

| Reader | Commit read | Verdict |
|---|---|---|
| `agy`, `gemini-helium-medium` | d78b30cf9 | fix first |
| opencode free, `iceman-free` | 7ed251768 | proceed |
| opencode Go free, `iceman-contributor-free` | 7ed251768 | fix first, on the brief alone |
| Advisor | 97cf3c454 | proceed after edits to the pull-request text |
| hosted Codex | 5ee886987 | 2 findings |

| # | Finding | From | Disposition |
|---|---|---|---|
| 1 | the count after `d_5` needs a reason for the other classes | `agy` | Survives, with another repair: the reader asked for `d_5 = 0` there as an input; Hodgkin (p. 31) needs no such input, since a filtration bounds the dimension by `2^rank` and the general inequality closes it. The README and the field name now say upper bound |
| 2 | `Q_1 x_17 = x_5^4` was missing for E_8, so the record held 1024 after `Q_1` where Lemma 3.3 gives 512 | the author, on reading p. 29 to 31 for finding 1 | Fixed; the script now requires the printed dimensions of Lemmas 3.2 and 3.3, and the old input fails that check |
| 3 | claim 1 confirmed at the wrong value | `agy` | Refuted by 2: the reader recomputed from the record's own inputs |
| 4 | the cycle `x_9 + x_3^3` changes the relations | `agy` | Fixed: the README names the collapse of p. 31 and no change of generator |
| 5 | the binomial paragraph omits `1 <= i <= p^r` | `agy` | Fixed |
| 6 | the listed squares do not determine every value of `Q_1` | both opencode readers | Boundary: the values are inputs, and the README names the relations (2) to (7) that give them. `iceman-free` derived `Q_1 x_17 = x_5^4` on its own |
| 7 | the pull-request text said that no review ran | Advisor | Fixed |
| 8 | the E_8 controls run serially for more than 100 ms (220 to 630 ms measured) | hosted Codex | Fixed: the derivation splits into factors that share no generator; the whole run takes 9 ms, and the old and new code agree on all 42 subsets of the images |
| 9 | the documentation maps link neither document | hosted Codex | Fixed |
