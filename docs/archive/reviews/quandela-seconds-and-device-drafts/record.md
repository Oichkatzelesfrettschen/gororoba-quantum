# Review record: free Quandela seconds, two Belenos cases and the Tuna-17 draft

Pull request 1368, tier T3 (gate files and a provider submission topic). `agy` on gemini-4-neon-low and `opencode` on
nemotron-3.5-lightning read 98c72ee12; nemotron ran nothing and held every claim, so `opencode` on subq-savant-1.4-free read 8944e532b. A
delta read by `agy` covered the commits after it. `agy` on gemini-4-carbon-medium read the persistence case itself, at the owner's request.
No further reader was offered to the owner for this pull request.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | Five rows of the month table cite no source for their duration | agy | survives | each row names its jobs or its estimate |
| 2 | Sentences still treat credits as the present price | agy, delta | survives | reworded in the runbook, strategy section 1 and the README |
| 3 | The change to seconds is stated as the settled cause of two zero charges | agy, Savant | survives | written as an inference; the change date too |
| 4 | The Tuna-17 readout control reuses an old shift and omits its own error | agy | survives | four batches measure both shifts in the session; the rule uses the error of the difference; totals corrected |
| 5 | Job order by `queued_at` can misassign the drift term | agy | refuted, rule tightened | queue and finish order agree in all 30 retained batches; the draft orders by finish time and voids a conflict |
| 6 | "No stated count" hides `monthly_quota` 200 | Savant | survives | the row names the field |
| 7 | One-computation jobs read 13 to 15 s; both sources read 14 | Savant | survives | row corrected |
| 8 | The readout shift includes the preparing pulse | Savant | survives | stated beside the figure |
| 9 | The return of the data is answered for Tuna-9 alone | Savant | survives | reworded |
| 10 | The offer extract and the claim evidence list are not enrolled in a gate | Savant | boundary | a dated source extract has no replay; the claim does not rest on the new record |
| 11 | A separation by readout assumes linearity in the state | Savant | boundary | stated as a limit in the draft |
| 12 | The persistence job repeats what retained runs show, and no plan reads it | carbon | survives | recomputed from the raw counts (seed_recurrence.py); the case closes without a job |
| 13 | The drift gate can pass a bias that changes the reading | carbon | survives | recorded as a repair before any successor; the size corrected by the delta read (finding 14) |
| 14 | A bias of 0.03 on every block fails the gate | delta | survives | 0.01 on every block, 0.02 to 0.04 on one |
| 15 | Seed and preparation direction stay confounded within a state | delta, Advisor | survives | stated in the record and the case |
| 16 | The closure of version 2 was attributed to the owner | Advisor | survives | written as a finding of the stored-run analysis |
| 17 | The readout rule fails for negative contrasts | hosted Codex | survives | effect and shifts share one orientation, projected on the retained sign |
| 18 | Coherence left by the ladder escapes the basis-state control | hosted Codex | survives | the verdict excludes population readout alone and no longer names the drive |

The one hosted Codex round read 7977a775c. The required test check then failed because a replayed record held floats; it now holds fixed decimals.

Findings: 18. Survives and fixed 15, refuted 1, boundary 2.
