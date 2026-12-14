# Brief: exact conditional arithmetic and recovery controls

Read the workspace `AGENTS.md`, the review sections of
`workspace/reference.md`, this repository's `AGENTS.md`, and the nested
instructions for Python, tests and documentation. Work read-only. Change
no source; make no commit, push, provider submission or cloud resource.
Optional deterministic checks use the pinned interpreter, run for at most
two minutes each and keep temporary output outside the repository.

Material: base `8075e68c108ddc5f7b542d8302cef95702c1c36d` to published code
head `4cc31dd6cbb22c949590526c55fc85b30bf6713e`. Source and test bytes equal
the locally reviewed head `2faa76374fbb508200a27179ae9d425f43efe3c3`;
the topic note updates two immutable source links. The five changed files are
`gororoba_quantum/conditional_arithmetic.py`, its test,
`tests/test_gram_recovery_boundaries.py`, and the conditional-arithmetic
and tensor-arithmetic topic documents. The inherited `gram_recovery.py`
belongs to PR 1294. The formal companion is gororoba-math at
`9652eeed4850a5ebc3f3a6f7451274f2ea977b85`.

## Claims under review

| Claim and status | Support | Falsifier |
|---|---|---|
| Computed: the intended three-state semiring satisfies its laws | `saturated_tables`, `check_semiring_tables` | A law fails or lawful alternative numerals are mistaken for the intended quotient |
| Computed: the composition transports the CD associator | `check_cd_transport`, saved `runtime.json` | A sparse product differs from `cd_core` or an actual nested composition differs from the predicted associator |
| Computed: the rational norm witness normalizes correctly | `exact_witnesses` | Squared norms, cross term or normalized probabilities disagree with exact arithmetic |
| Computed: Gram inversion agrees with independent contractions | `test_direct_left_action_contractions` | Any of the 154 symmetric input coordinates fails recovery |
| Computed: the extra trace bit selects the diagonal residue | `test_precision_and_trace_ambiguity` | Flipping that bit changes a mixed entry or produces a different diagonal shift |
| Computed: modular recovery has weaker guarantees than integer solvability | Odd-denominator and residual tests | The examples do not distinguish the claimed precision or scalar domains |
| Computed: modulo eight preserves signed zero-product orientation | `test_signed_zero_product_orientation_slice` | Counts, support, exact products or oriented residues differ |

## Questions

Check independence from the forward Gram-row generator, coordinate
conventions, strict dimensions and integer inputs, and the separation of
proof from a bounded census. Identify structural conjectures separately
with a falsifier and the cheapest deterministic check. Report any defect
by consequence with a file and line, command or exact counterexample.
