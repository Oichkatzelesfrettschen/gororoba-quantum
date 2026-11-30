# Review of the right-multiplication columns and the right-multiplication kernel map

The change adds statement S4 of [the sign-table Pauli structure](../../../evidence/cd-sign-pauli-structure/README.md)
with `right_columns.py` and `right-columns.json`, the right kernel map routing comparison
(`scripts/right_kernel_map_routing.py`, [its predictions](../../../evidence/annihilator-geometry/right-map-predictions.md)
and `right-map-routing.json`), a paragraph of [the annihilator-geometry program](../../../design/annihilator-geometry-program.md)
and three gates (pull request 1103).

The owner's question on local reviewers went unanswered for two hours and named no default, so no command-line reviewer
or red-teamer ran; the question stays open, and a later selection runs on the head this record names. The Advisor read
head 5ac43dcf0 with the diff and the hosted checks of 9d83d4edb. Its findings are fixed in 32b607a71.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| Hosted checks of 9d83d4edb: `test_every_replayed_record_is_declared_bound_float_free_or_exempt` failed, since `right-map-routing.json` held float half-sums | fixed in 5ac43dcf0: each half-sum is checked integral and stored as an integer; the CZ counts are unchanged. The local suite had omitted `tests/ci`; with it, 1807 passed |
| Advisor: S4 stated 2^k - 1 columns of degree k, which totals 2^(n-1) + 3 columns, not 2^n - 1; the recursion and the retained histogram give 2^(k+1) - 1 (n = 5: 9, 7, 15) | fixed in 32b607a71: the README states 2^(k+1) - 1, `validate` asserts the histogram at n = 3 to 8, and control 5 requires the old count to fail |
| Advisor: the predictions of fb8686675 cover the routing producer only | stated in the pull-request body: `right_columns.py` checks a proved statement and had no written prediction |
| Advisor: whether the S4 heading overstates the finite count | no change: the section separates the proved recursion from the count that rests on S1 |

## Round 2: local reviewers (owner selection of 2026-11-30)

The owner selected `codex` on gpt-daybreak-blue-latest at high effort as reviewer and `agy` on gemini-4-neon-high as
red-teamer. Both read head fdf0a48d7 on one brief per role, MCP servers off (codex kept arxiv and zbmath); both left the
tree clean. Codex could not run `right_kernel_map_routing.py --check` in its read-only sandbox (no temporary directory);
the red-teamer reproduced it. The raw reports stay in the session's ignored files. Fixes are in 2accbd785.

| Finding | Disposition |
|---|---|
| codex 1 and Neon 1: the program text called ker R_a the right kernel, against its own convention (right kernel ker L_a) | fixed: the right map reads the left kernel ker R_a = C ker L_a |
| Neon 1: for a real pure imaginary a, ker R_a = ker L_a, so "a separate family" overstated the difference | fixed: v in ker L_a has v_0 = 0 (proved in the program text), C acts as -1 there, and the record checks ker R_a = ker L_a exactly on all six operands; the right map is a cheaper compilation of the same measurement for real operands |
| Neon 2: R1 does not distinguish the right orientation diagonal from the left one | fixed after the Advisor round (below): the template diagonal must equal its derivation from the left tables |
| codex 2 and Neon 3: the column degree count is proved for every n by `right_row_degree` (gororoba-math `rocq/quantum/CdSignRowAnf.v`), and the S1 row degree by `sign_row_degree_all` | fixed: S4 cites the theorem and drops the finite qualifier; S1 and open item 1 now keep only the degree of f_n and of the associator sign open |
| codex 3: the index summary of R_a = -C L_a C omitted "pure imaginary" | fixed in `docs/README.md` |
| Neon 4: the record omitted the qiskit version, level, basis, seed source and input digests that `routing.json` carries | fixed |
| Neon 4: only the bound minus arm is routed; over seeds 56793 to 56802 e2 + e27 routes in 100 against 99 on every seed (red-teamer computation) | boundary: the bound arm is the comparison `routing.json` makes; the seed sweep stays open in the program text |
| Neon 5: seven right columns at every n >= 4 sit on the Walsh tie boundary, so their closest affine function is not unique | open, not recomputed here; S4 makes no closest-affine claim for columns |
| Neon conjectures: an exact flip-size histogram of the columns for n >= 5, and a parity drop deg(R_orient) < deg(L_orient) on every real pair, which would explain part of the CZ drop | open, hypotheses with cheapest tests in the report |
| codex conjecture: biregular incidence between degree-d right columns and degree-d associator phases | open, hypothesis |
| Hosted Codex round on head 082e5b67b: one thread, the F_2 degree calculations of `build_record` ran serially against the rule that independent CPU-bound loops use `parallel.py` | fixed: every degree goes through one `parallel.ordered_map` call, and the row degrees one level down reuse it; `--check` reproduces the record byte for byte |

## Advisor verdict (round 2)

The Advisor found the first disposition of Neon 2 untrue: `kernel_facts` read only the tables, so the left-orientation
mutant inside the right diagonal still passed. The record now requires the template's diagonal to equal the one derived
from the left tables through S4 (s(x, u) = -c(x) c(x XOR u) s(u, x), orientation from C K_L C); under the mutant every
half-sum stays 0, 4, 4, 8, 12, 12 and the diagonal check fails on all six operands, which `--self-test` (gate
`core-right-kernel-map-routing-self-test`) runs. It also asked for: "cheaper compilation" bounded to five of six
operands at this seed (done); the S4 consequence bounded by Proposition 4 of `docs/notes/cd_phase_degree.md`, which
already gives the column degrees and the right-hand onset (done: S4 adds the flip sets, their recursion and the operator
form); the PR body's stale kernel and finiteness statements (rewritten); the briefs in this record
([brief-review.md](brief-review.md), [brief-redteam.md](brief-redteam.md), worktree paths written as WORKTREE and
WORKSPACE); and a drift check before the merge.

## Open

- One seed and one optimization level fix the routed counts; a seed sweep is open.
