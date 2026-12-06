# Phase-referenced readout of the A_5 twist (PR 1179, A5-755): local review

The standing reviewer pair ran on one brief that covered PRs 1179 and 1180: codex on `gpt-daybreak-blue-latest` at medium
effort, and agy on `gemini-4-neon-medium` as red team, at head 1ea14ab8b. Both changed no file and ran no build or test
suite; each ran exact-arithmetic `python3 -I -c` checks under a second. Both called the algebra sound and found the observable
absent from the scalar-mutation identifiability, twist-moment, twist-invariant and zero-divisor-clock records. The
Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| Independent columns, unit Gram values and twists ran serially, outside `parallel.ordered_map`, while the gate declared `workers: all` | codex, agy | partly fixed in d4f02ba4e: columns and Gram values map through `parallel.ordered_map` in input order and `--check` reproduces the record bytes; the five-twist loop stays serial to avoid nested pools (the pool threshold: hosted Codex row below) |
| `gram_values` summed inputs e_1 to e_31 while the twist-moment record defines h_Q on all 32 coordinates; the omitted column adds 1 for every Q, so the comparison held | codex, agy | fixed in d4f02ba4e: the Gram value takes all 32 inputs |
| Ledger row A5-755 omitted the exploratory replay that preceded the predictions | agy | fixed in d4f02ba4e |
| Prediction chronology: 28d3e31df holds predictions.md alone; the producer arrives in 205127221 | codex, agy | confirmed; git cannot show that no untracked script existed, and the README discloses the prior replay |
| Circuit conjecture: a two-path interferometer whose ancilla X expectation is -sigma Q[10, 10] | codex | open hypothesis; the README names the circuit as undesigned |
| Circuit conjecture: the echo (L^I_(e_1))^dagger L^Q_(e_1) on (e_1 + e_11)/sqrt 2 reads Q[10, 10] as <Z_1> on five qubits | agy | open hypothesis; it compares against a reference product, which a circuit test must build from the sign network rather than from w |
| The Gram value duplicates `a5_twist_moments.gram_form` | Advisor | boundary: `gram_form` computes the 496-coefficient form of a named twist; the record compares the 31 diagonal values of a matrix it already holds |
| The README credited `ci-py3.14.7` with a `--check` of the pre-pool head | Advisor | fixed: the README names the replay of the final producer |
| Codex P1: the 31-item column and Gram maps fall below the default `min_items` of 64, so the pool never engaged | Codex (hosted) | fixed in d30b4a1ad: both maps pass `min_items=2`; `--check` reproduces the record bytes at 1 and 4 workers on the compute workstation |

Replay after the fixes, on the compute workstation (CPython 3.14.9 with sympy and python-flint) at d4f02ba4e:
`--check` against `result.json`, `--self-test` with and without `-O`, and the two bounded tests passed.
