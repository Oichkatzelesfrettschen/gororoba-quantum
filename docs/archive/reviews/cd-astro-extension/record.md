# Review record: six- and eight-term kernel-nuller extension

Pull request 1220 adds `scripts/cd_astro_nulling_extension.py` and its record
`docs/evidence/cd-astro-nulling/extension_result.json`: exhaustive six-term (index XOR 0) and eight-term (coset)
A_5 operand searches that reuse the exact counts and throughput enclosure of `scripts/cd_astro_nulling.py`, against
the textbook four-input bank and, after review, a 32-output Hadamard unitary.

The review is tier T3 (exhaustive hard numerics, a `ci/` path, a new gate). Reviewers: `codex` on gpt-6.2-sol at
high effort and `agy` on gemini-4-neon-high, one brief ([brief.md](brief.md)), both reading head 6702b5726. Offered
further readers through the question tool on 2026-12-10, the owner chose the pair alone. Raw output stays in the
ignored `docs/local/reviews/cd-astro-extension/`. The fixes are 267cd6bdd (script, tests, gate, record) and
7b5ca38b0 (README scope, dense check of the live-8 operand).

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | Gate `core-record-check-11` omits `workers`, so `ci/run_gates.py` exports one worker, and `tests/conftest.py` pins one worker under pytest whatever the gate requests; the 160 s figure was a 32-worker time | codex, agy | survives | standalone gate `core-cd-astro-nulling-extension-check` with `"workers": "all"`; through `ci/run_gates.py` it passed in 254.5 s on 32 workers (3,824 CPU s) at load average 65; `seconds` 260 |
| 2 | Throughput aggregation orders by upper endpoint alone; overlapping enclosures can pick a lower-valued witness, and a threshold verdict can read refuted when an enclosure straddles it | codex, agy | survives | the record keeps the largest lower and upper endpoints apart, labels the upper-bound witness, and reads each threshold as holds, misses or inconclusive; schema v2; both endpoints are 3/8 here |
| 3 | The record never checks whether another 3/8 operand has more than 6 live kernels | agy | survives | `max_rational_operands` 84 and `max_live_at_max_rational` 6 in the record |
| 4 | Tests and `--self-test` cover only a four-term operand; a mutation zeroing eight-term live counts passes them | codex, agy | survives | 11 tests: orbit coverage of `classes` for 4, 6, 8 terms, sparse against dense on a six-term operand with two or more dark rows, on the 3/8 witness and on a live-8 operand, `family` through the forced process pool and on a no-live input, threshold verdicts, both baselines, a CRLF byte mutant, retained-record totals |
| 5 | Per-set phase classes run in a serial loop inside one pool item | codex | survives | work items are (index set, block of 256 classes), one pool, reduced in order |
| 6 | `--out` writes with platform newline translation while `--check` compares UTF-8 LF bytes | codex | survives | `write_bytes(canonical(...).encode("utf-8"))` |
| 7 | README validation names group 09 for the four-term replay and `-k cd_astro` now selects both records; residual risk still says a live count above 6 and throughput above 1/4 stay open | codex, agy | survives | validation rows for group 10 and the new gate; residual risk restated with 8 live and 3/8 |
| 8 | The comparison omits the 56 outputs of the textbook bank; a 32-output unitary reaches 15 live kernels at 31/32 | codex, agy | survives | measured exactly: 31 dark, 15 live, throughput 31/32 with bright rows h_0 and h_31 at phase 1 + i (1/2 with real bright rows); recorded under `baselines` and in the README table |
| 9 | Six-term XOR-0 equal-modulus supports carry no kernel by a Walsh parity argument | codex, agy | survives | proof added to the README; the exhaustive run is its check |
| 10 | "counted twice" omits weight-1 real patterns | agy | survives | README states weights 1 and 2 |
| 11 | `core-self-test-09` keeps its pre-extension 12.5 s | agy | survives | 13.5 s, estimated as 12.5 plus the measured 0.8 s self-test, since group 09 fails on the compute host for an unrelated missing `threadpoolctl` |
| 12 | `classes` rebuilt per index set | agy | survives | `functools.cache` returning a tuple |
| 13 | Six-subsets of the best coset escape the parity argument and carry kernels | agy | open | the one subset tested, {1, 2, 9, 10, 17, 18} (XOR 3), has 0 live over 1,024 operands; 27 subsets untested |
| 14 | All 252 live-8 operands lie on 21 cosets {i, j} + span{8, 16}, 12 each | agy | refuted | the coset {1, 2, 9, 10, 17, 18, 25, 26} carries 8 live-8 operands, not 12, and 252 / 8 is not an integer count of 21 cosets |
| 15 | Conjugation and the order-7 automorphism act freely on live eight-term operands, so 14 divides every positive live bin | agy | survives as a check | every positive live bin of the record is a multiple of 14 (94,108 = 14 x 6,722 through 252 = 14 x 18) |
| 16 | The 3/8 witness has dark 24 and sigma_max^2 = 16 | agy | confirmed | dark 24, kernels 12, live 6 on both paths; sigma_max^2 = 8 x 24 / (32 x 3/8) = 16 |
| 17 | The extremizers split into two parallel affine planes by real and imaginary coefficient | codex | open | hypothesis; untested |

## Advisor

The Advisor read the reconciliation last, at head 267cd6bdd. It required the 3/8 live statement to match the bound the
record carries (done, "none of the 84 exceeds 6"), a dense cross-check of a live-8 operand (done), removal of an
octonion-copy measurement no retained file backs (done), a pull-request body without the removed gate and with the
estimated `core-self-test-09` value marked (done), the gate run through `ci/run_gates.py` itself (done, row 1), and a
collect-only check of tests a `-k "not group"` filter deselected; that check found `test_each_group_has_one_gate`,
which failed on a stale manifest copy on the compute host and passed once the branch files were synced.

## Hosted Codex rounds

| Head | Finding | Verdict | Fix |
|---|---|---|---|
| 69f2e48e4 | none ("Didn't find any major issues") | - | - |
