# Label swap, offsets and compiled schedules: a check of the scalar-mutation successor protocol

`result.json` is the output of [`scripts/a5_mutation_label_swap.py`](../../../scripts/a5_mutation_label_swap.py)
`--out`; `--check` recomputes it and compares bytes, and `--self-test` runs seven controls in normal and `-O` modes.
[predictions.md](predictions.md) holds L1 to L7, committed in bd0f42d0b before the producer; every prediction held.
Ledger row A5-725 (the W8 induced slice map of pull request 1091 holds A5-724).

The record checks a follow-up to the [identifiability record](../a5-scalar-mutation-identifiability/README.md) and its
successor design, supplied by the owner on 2026-11-29 after pull requests 1077 and 1081 merged. The follow-up makes
three claims:

- a fixed-scale encoding of left multiplication by e_1, fed equally often with reference and perpendicular inputs,
  gives 50 percent against 80 percent perpendicular labels among heralded shots at |t| = 1 against |t| = 2;
- swapping physical labels cancels separable multiplicative gains but not additive offsets;
- the pair-A twins of the [pathion complex kernel map](../../../results/live/2026-11-29T183039.871579Z/CASE-approval.md)
  route to 136 and 117 CZ on ibm_fez.

From these it asks, before a successor counts as a measurement, for matched compiled schedules, a dark-selector control
and an independently supplied blinded operator.

## Verdicts

| # | Claim | Verdict | Evidence in `result.json` |
|---|---|---|---|
| L1 | J_t = L^(t)_(e_1) has column norms 1 on e_0, e_1 and t^2 on e_2 .. e_31 | confirmed at t in {1, 2, -2, 1/2, 19/20, 21/20}, Fraction arithmetic on `cd_core` | `norms[*].reference_norms`, `perpendicular_norms` |
| L2 | perpendicular share of heralded shots t^2 / (1 + t^2): 1/2 at \|t\| = 1, 4/5 at \|t\| = 2 | confirmed for C in {2, 3, max(1, \|t\|)}; the share does not depend on C, so "fixed scale" means one scale shared by the two inputs, not fixed across t | `fraction_shared_scale` |
| L3 | per-input normalization erases the signal | confirmed: 1/2 at every t | `fraction_per_input_normalized` |
| L4 | L2 is the selector law r^2 / (1 + r^2) of the successor design at q = 1 | confirmed; the follow-up restates the first successor bullet as a heralded-label count | `selector_law_q1` |
| L5 | label swap cancels gains, not offsets | confirmed: the product of the two assignments' odds is t^4 for all gains (SymPy identity); with offsets the residual numerator is -C^4 d_a d_b t^4 + C^4 d_a d_b - C^2 d_a t^4 + C^2 d_a t^2 - C^2 d_b t^4 + C^2 d_b t^2, nonzero, and 136/9 against 16 at C = 2, t = 2, d_a = 1/50 | `label_swap` |
| L6 | resolution arms | 361/761 (0.4744) at t = 19/20 and 441/841 (0.5244) at t = 21/20, shifts of -0.0256 and +0.0244 | `shift_from_half` |
| L7 | compiled schedules of PR 1077 | confirmed on ibm_fez: every replica of e_1 + i e_3 carries 136 CZ, every replica of e_1 + e_3 117, the isolated reference pub one replica of 136, and pair B (e_1 +- i e_26, e_1 + e_26) 149 throughout | `schedules` |

## Findings beyond the predictions

- **Schedules by device.** On ibm_kingston and ibm_marrakesh both twin pairs share one count: 130 CZ for every pair-A
  member and 155 for every pair-B member. Only ibm_fez splits pair A (136 against 117). The fez pair-A readout of PR 1077
  is the one place where the complex circuit and its real twin ran on different schedules.
- **Offsets vanish at the null.** The offset residual numerator factors through t^2 - 1:
  C^2 (d_a + d_b)(t^2 - t^4) + C^4 d_a d_b (1 - t^4). At |t| = 1 the swapped-odds product equals t^4 = 1 whatever the
  offsets. A swap test of the A_5 hypothesis t = 1 keeps its size under additive offsets, while an estimate of t away
  from 1 is biased by them. This is post hoc: the predictions did not state it, and `validate` checks it as a labeled
  post hoc line.
- **Offset scale against the resolution arms.** The real-twin selector contrast of PR 1077 reads +-0.02 (CASE-approval.md,
  rule 2). That is a contrast of a different circuit, not a heralded fraction. It is the same order as the +-0.025 shift
  of the resolution arms and small against the 0.3 separation of |t| = 1 and |t| = 2.

## The three requirements against the successor design

| Requirement of the follow-up | Successor design item ([identifiability record](../a5-scalar-mutation-identifiability/README.md#successor-design-proposal)) | Status |
|---|---|---|
| matched compiled schedules | item 1 (circuits and compiled CZ counts, coherent-error audit per amplitude path) | covered in substance; this record adds the device dependence: ibm_fez split pair A, the other two devices did not |
| a dark-selector control | none | new: an arm with the selector held dark measures the additive offset that the label swap leaves |
| an independently supplied blinded operator | item 4 (blind arm built independently of the analysis) | covered |

## Scope

- L1 to L6 are exact statements about the ideal encoding. They assume no coherent or differential error beyond the gain
  and offset models.
- L7 reads the retained submitted circuits (`isa.qpy` of the three runs) and their `record.json`. Each CZ is assigned to
  the replica whose physical qubits hold both of its qubits, and the producer requires that no CZ falls outside every
  replica.
- The record proposes no hardware job. A successor case still needs the owner's approval
  ([AGENTS.md](../../../AGENTS.md#hardware-services)).

## Replay

    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --check docs/evidence/a5-mutation-label-swap/result.json
    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_mutation_label_swap.py --self-test

Run under the pinned interpreter `ci-py3.14.7` (Qiskit 2.6.2, SymPy and the repository's `cd_core`): 8.3 s wall and
5.6 CPU s for `--out` on the build host, 162 MiB peak. The gates are `core-a5-mutation-label-swap` and
`core-a5-mutation-label-swap-self-test`.
