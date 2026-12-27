# Review record: repeated 1 outcomes across consecutive circuits

| Reader | Head | Verdict |
|---|---|---|
| agy, tier T2 | f86b99af8 | revise |
| opencode iceman-contributor-free | 535aaf04a | revise |
| opencode beam-contributor | 535aaf04a | revise |
| agy, tier T3 | 41aabc8f8 | revise |
| opencode iceman-contributor-free (`auto-t3`) | 41aabc8f8 | revise |
| Advisor | the head after 41aabc8f8 that withdraws the class contrast | accept, after four corrections |
| hosted Codex round | 2c8658cad | two findings, both fixed |
| Advisor, second read | the fixes of the hosted round | accept after two printed errors of G, a test of the plain covariance and this record; all done |

Every reader reproduced the three JSON files and the tests.

| Finding | Disposition |
|---|---|
| The same-circuit control ignored the 1 ms floor of `prediction.md` | fixed: `S@1ms`; the control passes either way, every other value is unchanged, and the README states that the floor entered after the outcomes |
| Submission order is assumed to be execution order; the provider guarantees neither that nor a single batch | fixed: stated as an assumption that carries the contrast |
| Pairs into layered circuits are left out without a word | fixed: README, 398 of 2,351 circuits |
| Two sentences on the failed wrap control read past the recorded rule | fixed: one moved under the exploratory heading, one removed from `REPORT.md` |
| The synthetic study leaves out unequal readout errors, unequal qubits and fast drift | fixed: stated as untested |
| Figures of the deciding case: 46 s, 0.0055, 776 ones, 5 standard errors | fixed: 47 s, 0.006, a denominator of 777, and 3.4 to 4.4 with both errors |
| The jackknife carries shot noise alone; the shift wraps at the ends of a job | boundary: the first is stated in the table heading, the second touches a few shots of thousands |
| Class P holds reads that an x and an x return to ground; they carry 71 percent of its numerator, so the G and P contrast measures a mixture | fixed: recomputed from the raw records, added to `result.json` as `exploratory_strata`, and the contrast is withdrawn as a lead; the recorded estimator and verdict stay |
| Class G rests on few qubit-runs | fixed: stated, with the slope without the top five |
| The shifted baseline leaves lines near 30 and 60 Hz on slots of milliseconds | fixed: stated |
| One run was read before by an analysis that joins circuits, against `prediction.md`, and holds most of wrap G | fixed: stated in the README; the committed prediction keeps its bytes |
| The README changed the drift hypothesis and dropped readout errors | fixed: all hypotheses of `prediction.md` are named |
| The other-qubit rule fails at 261 us | fixed: stated |
| 47 s is slot time and leaves out the overhead of each job | fixed |
| "Twelve" runs against eleven prefixes | fixed: one prefix names two runs |
| Pairs into layered circuits stand in the counts of `inventory.json`; a second read does not mark a circuit as layered; twirled jobs are not rejected | boundary: `analyze.py` drops the first, the second concerns one circuit, and the twirled jobs yield no pair |
| A garbled sentence in `REPORT.md`; no link to this record | fixed |
| `prediction.md` gives the slope as c s exp(-gap/T); the exact factor also holds the excited fraction and the baseline, and the synthetic study plants a fraction of 0.5 in class P | boundary: the fit gives no T, so no reported value uses the factor; a new prediction has to carry it |
| Whether the lines near 30 and 60 Hz carry the excess is testable on the retained shots | fixed: tested as `exploratory_lines`; neither line alone does |
| The deciding case is sized on a slope that the median qubit does not have | fixed: stated, with the qubits it belongs on |
| Each jackknife replicate keeps the predecessor mean of all shots | hosted Codex round, fixed: each replicate takes the mean over the shots that remain, and a test compares it with direct recomputation; no slope and no control changes, and the standard errors of `result.json` move by at most 6 percent. In `synthetic.json` the plain covariance under planted drift moves most, from 0.0197 to 0.0002 in P and from 0.0090 to 0.0046 in G, and three fitted T by up to 5 us; the README quotes none of them. A second test covers that estimator |
| 2,652 run comparisons are made in series, each with a new scan of all rows | hosted Codex round, fixed: the estimates of a run are made once from its own rows; the section takes 67 to 75 ms, under the 100 ms limit |
