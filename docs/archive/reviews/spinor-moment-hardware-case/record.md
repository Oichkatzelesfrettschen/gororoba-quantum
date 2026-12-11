# Review: the six-qubit spinor-moment hardware case

Pull request 1234 (`spinor-moment-hardware-case`). Tier T3. codex (gpt-6.2-sol, high) and agy (gemini-4-neon-high) read
666b13ea0 from one brief. The owner declined further readers, and the Advisor read last. Both readers independently
confirmed the two preparation circuits, all 81 expanded term operators against the parent's, the qubit-wise
commuting grouping, the stabilizer witness and its hand values, the variance identity of the split-half estimator
(agy by a 50,000-trial multinomial Monte Carlo), and the commit order of the predictions.

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex | The phase-blindness claim extends to arbitrary device output; I_0/2 (x) one D state reads 0 with no Bell pairs | Fixed in c386c9a78: scoped to the Bell-steered family; a zero reading identifies no state without the witness |
| 2 | codex, agy | The registry statement gave 1/24 for 8|mu_3|^2, called the circuits six- and seven-gate, and left the witness values and the phase sweep unattributed | Fixed in c386c9a78 |
| 3 | codex, agy | The shot count grows as 1/F^2, not 1/F^4 (agy: 540, 672, 856, 2220, 13986, 56004 shots at F = 1 to 0.1) | Fixed in c386c9a78: the record computes the rows and the README states 1/F^2 |
| 4 | codex | The replay accepted a probability moved by 5e-7 | Fixed: floats below 1e-12 read 0, the replay compares within 1e-8 of max(1, abs(value)), and the moved probability now fails; the record is exempt from the runner-image byte binding with that reason, as its parent is |
| 5 | codex, agy | The stabilizer scan ran serially, seven times | Fixed in c386c9a78: one scan through `parallel.py`, cached |
| 6 | agy | `--out` wrote the record before checking the verdicts | Fixed in c386c9a78 |
| 7 | codex | The routing paragraph left out IBM's device-question exception | Fixed in c386c9a78 |
| 8 | agy | The PR body lacked exact commands and `not run` marks | Fixed in the PR body |
| 9 | agy | B_a and c_a were undefined in the README | Fixed in c386c9a78 |
| 10 | agy | The small `ordered_map` calls fall back to serial below 64 items | Unchanged: the threshold is `parallel.py`'s own design for a handful of items |
| 11 | agy | Line 33 of the predictions names only a = 1 under the S mutant, while q4 = 1 also phases a = 3 | Unchanged: the prediction keeps its bytes; the addendum's overlap (1 - i)/2 counts both components |

## Advisor

The Advisor confirmed the computation and asked for:
- the scope fix in the docstring, the `EXPECTED_FAILURES` comment and a dated correction to the predictions;
- a reading of the hosted checks, which then failed on the runner-image record rule (finding 4's exemption fixes it);
- this record;
- the per-observable arms of the hardware-probe rules, now in the README.
