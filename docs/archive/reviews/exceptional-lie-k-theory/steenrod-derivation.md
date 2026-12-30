# Review of the Steenrod derivation of Q_1

Change: `docs/evidence/exceptional-lie-k-theory/` (README, script, record), pull request 1465, tier T2 (structured data, 123
changed lines).

The brief stated six claims, each with a falsifier: the Adem reduction is right; the evaluation on `x_3` is right; the table of
the README and the cut by heights hold for all five groups; `Q_1 x_15 = x_9^2 + Sq^2 Sq^1 x_15` with an open term of 0 or
`x_3^6` in E_8; every value that stays an input is named; the text claims no more.

| Reader | Commit read | Verdict |
|---|---|---|
| `agy`, `gemini-helium-medium` | e26eabd5e | proceed, 3 findings of low severity |
| opencode Go free, `iceman-contributor-free` | e18cdb042 | proceed, 2 minor findings |
| opencode Go free, `beam-contributor` | e18cdb042 | proceed, none |
| Advisor | 6f3bc8aeb | proceed, 1 check asked; it derived the five values of the table again by hand |

| # | Finding | From | Disposition |
|---|---|---|---|
| 1 | `adem()` does not refuse a pair outside `0 < a < 2b` | `agy` | Fixed: it raises. No derived case reaches one |
| 2 | F_4 has no `x_17`, so the README derives its `Q_1 x_15 = 0` from a relation it lacks | `agy` | Fixed, and more than wording: degree 18 of F_4 holds `x_3 x_15`, so the zero is an input, and the README lists it |
| 3 | the inputs are miscounted, and `Q_1 x_27 = 0` in E_7 is missing | `agy` | Fixed |
| 4 | `check_images()` passes the `x_15` of F_4 by an empty cut | `iceman-contributor-free` | Kept: the comment at that line says that the cut only repeats the input |
| 5 | "Four values" counts five or more | `iceman-contributor-free` | Fixed: the count is gone |
| 6 | whether the open term of `Q_1 x_15` in E_8 moves the count | Advisor | Settled: a change of two generators turns one value into the other, and the README gives it; a rank computation with either value gives 512 |

Three readers checked the Adem products apart from the script: by the action on polynomials and by Lucas's theorem (`agy`), by
the binomial formula, and in Sage as its reader reports. They agree.
