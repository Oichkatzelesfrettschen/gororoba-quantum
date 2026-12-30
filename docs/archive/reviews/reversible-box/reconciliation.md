# Reconciliation: reversible transit scoring

Pull request 1638. Tier T3 by size (325 changed lines). Both readers read commit d57bae611 on [one brief](brief.md); the copy for
`vibe` added a report deadline. Neither saw the other's findings. Fixes are in 3c2025a29aa5.

| Reader | Model | Verdict |
|---|---|---|
| `vibe` in tmux | `mistral-5-0-flash`, max | fix first, 12 findings |
| `opencode` | `opencode-go/deepseek-v4.1-flash`, high | fix first, 7 findings |

A second pass on the fixed head added `agy` ("Second pass" below).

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
| O7 | The paragraph on photon phase repeats coefficient 6 of the hardware-bounds record | Survives for photon phase. Fixed in 3c2025a29aa5 by a link. That fix also removed the sentences on a second exposure, classical postprocessing and optics, which have no other home; 9cb5ed3a9ecd restores them |

## Findings of the acting session

| Id | Finding | Disposition |
|---|---|---|
| S1 | Two hits at two rounds give each address probability 1/8, the output of an empty bank. A dip wider than one phase bin can mark two phases | Survives. Fixed in 3c2025a29aa5: section "Some hit counts look like none", with a bank that asserts it; extended by row G5 |
| S2 | The second timing pair (8.26 and 120.44 ms) is absent from the cited file, which holds 13.94 and 134.60 ms alone | Survives. Fixed in 3c2025a29aa5: removed |
| S3 | The construction is far from minimal. An equivalent circuit that shares address products takes 123 CZ per round against 2215, both before routing and after an optimizer that cancels 12 of the 2227 counted in the record | Survives as exploratory (Qiskit 2.6.2, unseeded, outside the record). Fixed in 3c2025a29aa5: the table is named as no lower bound |
| S4 | All six arXiv links, the Tsang DOI and the TESS page resolve to the works named. The TESS page describes target pixel and light curve files | Confirmed, no change |

## Advisor

The Advisor read the head f53993fde with every row above. It confirmed each disposition except two and changed no conclusion.

| Id | Ruling | Disposition |
|---|---|---|
| O7 | The fix removed more than the duplicate | Fixed in 9cb5ed3a9ecd |
| S4 | The TESS page had only a status check | Closed: the page was opened, row S4 |
| A1 | Controls added after review sit beside a preregistered result without a label | Fixed in 9cb5ed3a9ecd |
| A2 | The review tier names two files that may read this directory | Refuted: `po175_map_null.py` globs `*.tsv.gz` in its output directory, and `gororoba_quantum/tess/__init__.py` names the README in a docstring |
| A3 | The record names a Node version that the fixed head did not run on | Fixed in 9cb5ed3a9ecd: the versions run are listed, 22.24.0 and 24.22.1 for this head |
| A4 | The fault-free weights 0.0145 and 0.00021 have no assertion, and the replay is in no gate | Boundary: both weights are powers of 0.9981, and the calibration now carries its date |

## Second pass

Both readers read 5d242198a on [one brief](brief-second-pass.md) and answered "fix first": `agy` on `gemini-4-neon-high` with 5 findings,
`opencode` on `opencode-go/deepseek-v4.1-flash` at high with 8. Fixes are in abc208499514.

| Id | Finding | Disposition |
|---|---|---|
| G1 | The text sends a smaller circuit to the 14-qubit simulation rule, while the one in this record holds 15 qubits | Survives. Fixed: the text cites the routing row for exact distributions, which excludes both |
| G2 | The 64-pair loop ties the phase to the first word, so phases 6 and 7 never hold a hit | Survives. Fixed: every pair runs at every phase |
| G3, P2 | The label of the later controls contradicts the predicted dirty workspace, omits the dead-mark control and the hardware section, and shares a paragraph with the predicted results | Survives. Fixed: two paragraphs, with the predicted and unpredicted parts of the uncomputation run named |
| G4 | Uncomputation, table rows, the 1191 count and unknown gate names lack exact assertions, and the ten-trial line multiplies the wrong count | Survives. Fixed: exact values 31/32 and 147/512, all eight rows, derived counts, a refusal of unknown gates |
| G5 | Three and four hits are possible at total 64. Three are suppressed to 3/128 at two rounds; four are uniform after every number of rounds | Survives, and it corrects S1. Fixed: a table for one to four hits, with a bank for each |
| G5, P6 | 2215 here and 2227 in the record count one round before routing | Survives. Fixed in row S3: the optimizer cancels 12 of 2227 CZ |
| P1 | Row V2 says each threshold mutant fails, and a cutoff of 4.1 passes | Survives in the row, corrected here: a cutoff from 4 up to 5 gives the same verdict on every integer sum, so it is equivalent. The score itself is now checked against its closed form and at a second width |
| P3 | A Boundary row needs a follow-up issue | Refuted: `AGENTS.md` ("Reviews and merges") asks for the issue in a reply to a hosted review thread. The weights of row A4 are now asserted. Boundary: the replay stays outside `ci/gates.json` |
| P4 | "Free of gate faults" counts CZ faults alone | Survives. Fixed: the text says two-qubit faults and names what it leaves out |
| P5 | The unit comparison stops at 1191 gates | Survives. Fixed: the 4454 two-qubit gates give 0.134521 and 32 trials |
| P7 | The expression is the likelihood at a trial depth, and the cited search finds a minimum | Survives. Fixed: both reworded, with the maximized value A^2/(2 I) |
| P8 | The text points to a schedule that it does not give | Survives. Fixed: it says so, and marks the wide-dip remark as untested |

Of 29 single-change mutants written for this pass and run on abc208499514, 27 fail and two pass; both passing ones move the cutoff inside the
equivalent range.

The Advisor confirmed every row above and asked for two changes.

| Id | Ruling | Disposition |
|---|---|---|
| B1 | The record states the 15-qubit circuit as a result, while only the unseeded compile below supports it | Fixed in e687d2588108: labeled exploratory, with a link |
| B2 | A shortened bank loop still passes, and the other surviving mutants of the readers have no disposition | Fixed in e687d2588108: the program asserts 522 banks. Boundary for the rest: a confidence of 0.0105 gives the same trial counts, the input bounds only guard banks written in the file, and a looser tolerance passes on correct values by construction |

## Hosted Codex round

One round on 69f427870, one finding.

| Id | Finding | Disposition |
|---|---|---|
| C1, P1 | The 512 word-pair checks run in series past the 100 ms limit (318 ms measured by Codex), without a recorded time | Survives. Fixed in fe1dd52d2226: each check follows one basis state, the loop takes 25 to 31 ms, and the record states the times. The mutant results of the second pass are unchanged |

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
