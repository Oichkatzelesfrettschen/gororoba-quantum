# Review record: a placeholder for the workstation name

Pull request 1366, tier T2. `agy` on gemini-4-neon-low and `opencode` on nemotron-3.5-lightning read 1bbef7f2b, before the revert.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The decoder change reads every circuit as 24 modes | agy | survives | reverted; the hardening is separate work |
| 2 | Five checksum rows moved, not four | agy | survives | body corrected: three pinned files, five rows |
| 3 | Other bytes changed beside the name | nemotron | refuted | the changes it lists are the checksum rows |
| 4 | `predictions.timestamp` no longer matches the new digest | agy | refuted | the file holds a time and no digest |
| 5 | A lowercase copy of the name stands in a branch name | agy | survives | replaced |
| 6 | Digests in sibling checkouts | Advisor | boundary | one hit, in a dated private snapshot that nothing checks |

Findings: 6. Survives and fixed 3, refuted 2, boundary 1.
