# Phase-referenced readout of the A_5 twist (PR 1179, A5-755): local review

The standing reviewer pair ran on one brief that covered PRs 1179 and 1180: codex on `gpt-daybreak-blue-latest` at medium
effort, and agy on `gemini-4-neon-medium` as red team, at head 1ea14ab8b. Both worked read-only; neither ran a build or a
test suite, and each ran at most one exact-arithmetic snippet. Both called the algebra sound and found the observable
absent from the scalar-mutation identifiability, twist-moment, twist-invariant and zero-divisor-clock records. The
Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| Independent columns, unit Gram values and twists ran serially, outside `parallel.ordered_map`, while the gate declared `workers: all` | codex, agy | fixed in d4f02ba4e: columns and Gram values map through `parallel.ordered_map` in input order; `--check` reproduces the record bytes |
| `gram_values` summed inputs e_1 to e_31 while the twist-moment record defines h_Q on all 32 coordinates; the omitted column adds 1 for every Q, so the comparison held | codex, agy | fixed in d4f02ba4e: the Gram value takes all 32 inputs |
| Ledger row A5-755 omitted the exploratory replay that preceded the predictions | agy | fixed in d4f02ba4e |
| Prediction chronology: 28d3e31df holds predictions.md alone; the producer arrives in 205127221 | codex, agy | confirmed; git cannot show that no untracked script existed, and the README discloses the prior replay |
| Circuit conjecture: a two-path interferometer whose ancilla X expectation is -sigma Q[10, 10] | codex | open hypothesis; the README names the circuit as undesigned |
| Circuit conjecture: the echo (L^I_(e_1))^dagger L^Q_(e_1) on (e_1 + e_11)/sqrt 2 reads Q[10, 10] as <Z_1> on five qubits | agy | open hypothesis; it compares against a reference product, which a circuit test must build from the sign network rather than from w |

Replay after the fixes, on the compute workstation (CPython 3.14.9 with sympy and python-flint) at d4f02ba4e:
`--check` against `result.json`, `--self-test` with and without `-O`, and the two bounded tests passed.
