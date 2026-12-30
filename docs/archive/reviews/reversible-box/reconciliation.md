# Reconciliation: reversible transit scoring

Pull request 1638. Tier T3 by size (325 changed lines). Both readers read commit d57bae611 on [one brief](brief.md); the copy for
`vibe` added a report deadline. Neither saw the other's findings. Fixes are in 3c2025a29aa5.

| Reader | Model | Verdict |
|---|---|---|
| `vibe` in tmux | `mistral-5-0-flash`, max | fix first, 12 findings |
| `opencode` | `opencode-go/deepseek-v4.1-flash`, high | fix first, 7 findings |

Not run: the `agy` first reader and the hosted Codex round. The owner named the two readers above and the Advisor for this review.

## Findings

| Id | Finding | Disposition |
|---|---|---|
| V1, O1 | The circuit is no candidate for an IBM Heron run: 12 qubits against the routing rule, a signal no affordable shot count resolves, and a classical pass that already answers it | Survives. Fixed in 3c2025a29aa5: section "This circuit is no hardware candidate" |
| V2 | Mutants of the threshold, cost formula, noise denominator and trial count pass | Survives. Fixed in 3c2025a29aa5: each now fails an assertion |
| V3, O5 | "Measures" in the README line and the pull-request title is wider than a computed count | Survives. Fixed in 3c2025a29aa5 for the README; the title is changed on the pull request. Refuted in one part: the title both readers failed to find is the pull request's, not the file's heading |
| V4 | Gate count, noise value and trials follow the words of the bank (655 operations on another one-hit bank) | Survives. Fixed in 3c2025a29aa5: stated beside the table |
| V5, O3 | No fixture has a pair sum of 0, 1, 2, 4, 12 or 14, so a wrong mark (`Z(9,8,6)`) and a wrong threshold (3.9) pass; no bank has two hits | Survives. Fixed in 3c2025a29aa5: one bank for each of the 64 word pairs, and a two-hit bank |
| V6, O2 | The history shows the order of the text and not of the runs; the program enters with its results, and the signed-zero correction has no artifact | Survives. Fixed in 3c2025a29aa5: the results section says so. The recorded prediction text keeps its bytes |
| V7 | The cost table matches an independent hand count | Confirmed, no change |
| V8 | A and I suffice; both precision bounds hold | Confirmed, no change |
| V9 | The scaling statements hold as worded | Confirmed, no change |
| V10 | No statement duplicates the earlier hardware-bounds record; its measured Grover retention is uncited | First half refuted by O7, with both line ranges. Second half: Boundary, the record now links the bounds record, which holds the retention |
| V11 | The noise prediction holds for any rate, and a mark that does nothing passes the null controls | Survives. Fixed in 3c2025a29aa5: the value is asserted and the results name the checks that see a dead mark |
| V12, O6 | Dirty workspace and some counts are argued and not asserted | Survives in part. Fixed in 3c2025a29aa5: a run without uncomputation, the scratch count and the trials are asserted. Boundary: 592 of 703 is 8 x 36 + 8 x 38 from the printed loads, and the classical pass count is arithmetic |
| O4 | 0.530992 rests on the counting unit; the same rate on the 1191 expanded gates gives 0.374159 and ten trials | Survives. Fixed in 3c2025a29aa5: both values stated and asserted |
| O7 | The paragraph on photon phase repeats coefficient 6 of the hardware-bounds record | Survives. Fixed in 3c2025a29aa5: replaced by a link |

## Findings of the acting session

| Id | Finding | Disposition |
|---|---|---|
| S1 | Two hits at two rounds give each address probability 1/8, the output of an empty bank. A dip wider than one phase bin can mark two phases | Survives. Fixed in 3c2025a29aa5: section "Two hits look like none", with a bank that asserts it |
| S2 | The second timing pair (8.26 and 120.44 ms) is absent from the cited file, which holds 13.94 and 134.60 ms alone | Survives. Fixed in 3c2025a29aa5: removed |
| S3 | The construction is far from minimal. An equivalent circuit that shares address products takes 123 CZ per round against 2215, both before routing | Survives as exploratory (Qiskit 2.6.2, unseeded, outside the record). Fixed in 3c2025a29aa5: the table is named as no lower bound |
| S4 | All six arXiv links, the Tsang DOI and the TESS page resolve to the works named | Confirmed, no change |

## Exploratory compile against the retained Heron snapshot

Qiskit 2.6.2 at optimization level 3, noise-aware, best of three unseeded compiles, gate errors alone. Contrast is the
returned probability above 1/8. Decoherence is left out and lowers the first two rows further: 375 microseconds a round exceeds the
143 microsecond median T2 of ibm_kingston. These figures select no design and enter no record.

| Circuit on ibm_kingston, one round | Qubits | CZ | Duration (microseconds) | Contrast | Shots for 5 sigma |
|---|---:|---:|---:|---:|---:|
| the recorded circuit | 12 | 4165 | 375 | 0.00043 | 15,000,000 |
| shared address products, same words | 15 | 375 | 21 | 0.32 | 26 |
| three-qubit oracle after a classical solve | 3 | 17 | 2 | 0.64 | 7 |

The last two rows pass the noise test and answer nothing that the exact simulation leaves open.
