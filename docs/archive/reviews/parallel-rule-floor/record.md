# Review record: the 100 ms floor of the process-pool rule

Pull request 1356, tier T3 (the change alters what a rule requires). The owner decided the exception on 2026-12-22 after two
hosted Codex findings on loops of 1 to 2 ms (pull requests 1339 and 1347). `agy` on gemini-4-neon-low and `opencode` on
subq-savant-1.4-free read 817e7f523 on one brief of five claims.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | `.github/copilot-instructions.md` repeats the rule without the exception | Savant | survives | the line names the exception |
| 2 | `docs/design/operating-rules-contract.md` repeats the rule | both | boundary | the line stands in the appendix that quotes a proposed guide of an earlier date |
| 3 | `docs/PYTHON.md` leaves a loop of exactly 100 ms open and omits the recorded time | both | survives | the row reads "except one recorded under the 100 ms floor" |
| 4 | The two guides name different sizes | Savant | survives | both read "at the largest size its callers use" |
| 5 | The exception names no host | Savant | survives | the time is measured on the build host |
| 6 | A loop between 100 and 113 ms must pool although one pooled run is slower | Savant | boundary | the owner set 100 ms, which accepts that band; a process with several pooled loops pays the start once |
| 7 | A line of `ci/AGENTS.md` runs past the paragraph width | agy | survives | rewrapped |
| 8 | The rewrap of row 7 moved the long line one sentence down | Advisor | survives | rewrapped to the end of the sentence |
| 9 | The pin search left out `docs/PYTHON.md` and gororoba-open | Advisor | survives | `review_tier.py --pins` over three checkouts names no pinned bytes |

The Advisor read d13ac53d1 last and found the rule text to match the owner's choice. The owner chose no further reader and
approved the size and build-host conditions with the merge.

Findings: 9. Survives and fixed 7, boundary 2.
