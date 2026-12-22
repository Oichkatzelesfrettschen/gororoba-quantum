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
| 6 | A loop between 100 and 113 ms must pool although one pooled run is slower | Savant | refuted | the pool starts once per process, so a later loop pays the warm cost; the owner set 100 ms |
| 7 | A line of `ci/AGENTS.md` runs past the paragraph width | agy | survives | rewrapped |

Findings: 7. Survives and fixed 5, boundary 1, refuted 1.
