# Review record: archive audit extension and ds-frontier replay of the GPT-Ada crosswalk

Pull request 1339, tier T3 (`workspace/review_tier.py`, hard numerics). `agy` on gemini-4-neon-low and `opencode` on
subq-savant-1.4-free read two heads each: the archive extension, then the replay and the three-term ratio
(66ec35375). The owner chose no further reader. The Advisor read 909e016c5 last.

## First pass: archive extension and zero-divisor pairs

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | The record uses the past tense, and the test does not pin the pair keys | agy | survives | fixed in da0eb4c55 |
| 2 | A substituted zero-divisor pair passes the test | Savant | survives | fixed in 8a480627b: the keys derive from the operands |
| 3 | A failed identity exits 0 | Savant | survives | fixed in 8a480627b: `require` raises |
| 4 | The module docstring omits the new check | Savant | survives | fixed in 8a480627b |
| 5 | "10 of them" is ambiguous | Savant | survives | fixed in 8a480627b: 10 of the 135 conversations |
| 6 | The HTML decoding sentence overstates one pass | Savant | survives | fixed in 8a480627b: at least one of two passes |
| 7 | Serial CPU-bound loops over levels and pairs | Savant | survives | the three singularity levels map through `parallel.py`, with byte-identical output; the 105-pair sedenion loop stays serial at 2 ms, below the start-up cost of a pool |
| 8 | `--max-level` bounds only the span table | Savant | survives | the option's help states its scope |

## Second pass: replay and three-term ratio

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 9 | All eight claims hold | agy | confirmation | no change |
| 10 | The docstring reads as if the Weyl factor could be dropped | Savant | survives | fixed in 909e016c5: its value at the base lengths cancels, its rho^-10 stays in the exponents |
| 11 | The power rho^(-39/2) has no derivation | Savant | survives | fixed in 909e016c5: derived from the energy density, and confirmed by a fourth basis function |
| 12 | The 1e-14 agreement names no cutoff | Savant | survives | fixed in 909e016c5: `ds_frontier_ray_fit.py` computes it at the cutoff of the fit |
| 13 | The g_eff range names no shear row | Savant | survives | fixed in 909e016c5 |
| 14 | The list files have no counts | Savant | survives | fixed in 909e016c5: the shared, group, sectioned and feedback lists hold none (sweep summary) |
| 15 | The date 2026-12-22 lies in the future | Savant | refuted | it is the UTC date of the run; the header now says that sections date their own runs |
| 16 | Lambda/M_4^2 and V/M_4^4 cannot name one number | Savant | refuted | Lambda = V/M_4^2; the note states the identity |
| 17 | The 2^(n-3) count is a conjecture and a hard `require` | Savant | boundary | code merged in PR 1335; the script's contract is to raise when a check fails, so a counterexample stops the run and prints its level |
| 18 | The test pins five decimals, not each coefficient | Savant | boundary | a change below that floor alters no statement of the record; `ds_frontier_ray_fit.py` compares A, B and C with the fit to 1e-12 |
| 19 | The ray fit ran outside the environment its prediction names | Advisor | survives | rerun with Python 3.12.16, numpy 2.2.6 and scipy 1.17.1; every quoted digit is unchanged |
| 20 | The first residual of the P3 table came from that earlier run | Advisor | survives | the table reads below 1e-12, with the value of each host in the text |

## Hosted Codex, ff1faced9 and a55fadaa1

| # | Finding | Verdict | Evidence or fix |
|---|---|---|---|
| 21 | The ray fit evaluates its independent energies serially, 147 of them | survives | 98 evaluations (two fits share one shear set) map through `parallel.py`; the output at cutoff 3800 equals the serial output byte for byte |
| 22 | Acting session: the note calls the base ring of the Lean module commutative | survives | the module assumes a non-associative star ring, and the note says so |
| 23 | The winding sum of `dst_ratio_at_printed_minimum` maps its slices serially | boundary | the whole check runs in 2 ms at its cutoff of 2200 (five calls: 12, 2, 2, 2, 2 ms), below the start-up cost of a pool; `parallel.py` sets its item floor for the same reason |

The wait script requested the round on a55fadaa1 when the head moved.

Findings: 23. Survives and fixed 17, boundary 3, refuted 2, confirmation 1.

## Wording of the replay differences (pull request 1345, T1)

The pair that read the retained replay logs for the workspace ledger found two sentences of results.md P3 wrong. `agy` on
gemini-4-neon-low and `opencode` on subq-savant-1.4-free then held the three claims of the correction.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 24 | The 12 transcripts do not all differ in trailing digits near 1e-12 | Savant | survives | rounding-level gradients differ by factors; the text says so and names the nine-line cut |
| 25 | The build names eight deprecated declarations, not two | agy, Savant | survives | 19 messages over eight names, and 14 hint lines, make the 33 lines that hold the word |
| 26 | The log does not show that all 12 differ in floating-point output alone | Savant | survives | the text speaks of the shown lines |
| 27 | The gradient pair does not say which value is the reference | Savant | survives | named in the text |

The Advisor read b3bc64371, asked for the count of row 25 to be derived from the log, and raised nothing else on the text.

Findings of this part: 4, all fixed.
