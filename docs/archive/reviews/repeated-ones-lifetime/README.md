# Review record: repeated 1 outcomes across consecutive circuits

| Reader | Head | Verdict |
|---|---|---|
| agy, tier T2 | f86b99af8 | revise |
| opencode iceman-contributor-free | 535aaf04a | revise |
| opencode beam-contributor | 535aaf04a | revise |

All three reproduced the three JSON files and the tests.

| Finding | Disposition |
|---|---|
| The same-circuit control ignored the 1 ms floor of `prediction.md` | fixed: `S@1ms`; the control passes either way, every other value is unchanged, and the README states that the floor entered after the outcomes |
| Submission order is assumed to be execution order; the provider guarantees neither that nor a single batch | fixed: stated as an assumption that carries the contrast |
| Pairs into layered circuits are left out without a word | fixed: README, 398 of 2,351 circuits |
| Two sentences on the failed wrap control read past the recorded rule | fixed: one moved under the exploratory heading, one removed from `REPORT.md` |
| The synthetic study leaves out unequal readout errors, unequal qubits and fast drift | fixed: stated as untested |
| Figures of the deciding case: 46 s, 0.0055, 776 ones, 5 standard errors | fixed: 47 s, 0.006, a denominator of 776, and 3.4 to 4.4 with both errors |
| The jackknife carries shot noise alone; the shift wraps at the ends of a job | boundary: the first is stated in the table heading, the second touches a few shots of thousands |
