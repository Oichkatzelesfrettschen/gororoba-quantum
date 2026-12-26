# Review record: the 8-bit kernel with its matrices inside the L2 cache

Subject: the residency predictions, driver, rates, profiles, results and profile reader of
`docs/evidence/tess-tglc-star-model/`, with their test. Tier T3 (the driver runs under sudo).

## Readers

| Reader | Head | Result |
|---|---|---|
| agy, gemini-4-neon-high | e9e51b92c | four blocking and two minor findings. The run exited 5 on branch-tracking entries of the shared git config; the report is complete |
| opencode `auto-t3`: opencode-go/deepseek-v4.1-flash | eb851f17b | not run: the plan's weekly allowance is spent |
| opencode `auto-t3`: opencode-go/iceman-contributor-free (no high variant) | eb851f17b | two minor findings |

## Findings

| Id | Reader | Finding | Outcome |
|---|---|---|---|
| F1 | agy | The note infers latency over bandwidth, while the DRAM moves 342 and 326 GB/s at the two clocks | survives: the inference is withdrawn, and the note leaves the two apart as open. The subject of e9e51b92c still names DRAM latency; the note governs |
| F2 | agy | The note leaves out the unread stall split, the L2 clock that was not measured, and the 15 processes behind one column | survives: all three stated; the L2 lag is derived from this run (0.873) |
| F3 | agy | The driver's header promises a reset on every exit but SIGKILL, and a second signal can cut the reset short | survives: the header names the signals, and later signals are ignored during the reset. With a stand-in for sudo and TERM sent twice to the process group, the former driver's reset is cut short and the present one's completes |
| F4 | agy | The profile reader accepts NaN, wrong units, a wrong kernel, a copied profile and zero bytes | survives: each raises, with tests; the CSV files are committed and regenerate the JSON byte for byte |
| F5 | agy | A wrong metric name passes the option check; a relative output directory resolves in the wrong place; extra arguments pass | survives: the first is stated in the note, the others are fixed |
| F6 | agy | Two counter labels are loose | survives: both reworded |
| F7 | opencode | No test covers the clock check of the reader script | refuted: with the tolerance widened to 9.0 the test of unusable sets fails |
| F8 | opencode | The note does not say that rates and profiles come from different runs | survives: stated |

## Advisor

On b348844e4: the outcomes of F1, F2 and F4 to F8 hold. It asked for a test that tells the two drivers apart (F3, done), for the purpose of the
reader's 2 percent clock guard in the script (done), and for the note on the subject of e9e51b92c (F1, done).

## Hosted round

Codex read c5a39cda3 once.

| Id | Finding | Outcome |
|---|---|---|
| C1 (P2) | The driver prints a failed run or profile and still exits 0 after `DONE` | survives: it finishes the steps, resets the clock, prints `FAILED` and exits 1. With a stand-in for sudo whose profiler fails at one size, the former driver exits 0 and this one exits 1. The first run showed the defect: its four failed profiles gave rc=200 at two steps and exit 0. The retained rates are the timed parts of that run, which succeeded, and the profiles come from the second run, whose steps read rc=0 |

agy gemini-4-neon-high read that fix (978aa3f77): the exit status and the reset hold on each path under bash and dash; one blocking finding on
this table, which had called both runs free of failures, is corrected above.
