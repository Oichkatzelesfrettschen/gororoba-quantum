# Label swap, offsets and compiled schedules: a check of the scalar-mutation successor protocol

`result.json` is the output of [`scripts/a5_mutation_label_swap.py`](../../../scripts/a5_mutation_label_swap.py)
`--out`; `--check` recomputes it and compares bytes, and `--self-test` runs seven controls in normal and `-O` modes.
[predictions.md](predictions.md) holds L1 to L7, committed in bd0f42d0b before the producer. Six held as written. The
offset clause of L5 failed at |t| = 1 (see the L5 row); the predictions file keeps its committed text.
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

The share law t^2 / (1 + t^2) itself is not new. Ledger row A5-723 of the
[W8 special-fiber sub-loci record](../a5-w8-special-fiber-subloci/README.md) (pull request 1090) proves it as the
commutator-leg fraction of L^(t)_(e_1 + i e_2) on span_C(e_0, e_3). L1 to L4 below confirm the follow-up's own encoding
(left multiplication by e_1 on e_0 and e_k) and agree with A5-723. This record adds three things: the label-swap
algebra, the compiled schedules by device, and the map of the three requirements onto the successor design.

## Verdicts

| # | Claim | Verdict | Evidence in `result.json` |
|---|---|---|---|
| L1 | J_t = L^(t)_(e_1) has column norms 1 on e_0, e_1 and t^2 on e_2 .. e_31 | confirmed at t in {1, 2, -2, 1/2, 19/20, 21/20}, Fraction arithmetic on `cd_core` | `norms[*].reference_norms`, `perpendicular_norms` |
| L2 | perpendicular share of heralded shots t^2 / (1 + t^2): 1/2 at \|t\| = 1, 4/5 at \|t\| = 2 | confirmed for C in {2, 3, max(1, \|t\|)}, and equal to the law of A5-723; the share does not depend on C, so "fixed scale" means one scale shared by the two inputs | `fraction_shared_scale` |
| L3 | per-input normalization erases the signal | holds by definition: each normalized column has norm 1, so the share is 1/2 | `fraction_per_input_normalized` |
| L4 | L2 is the selector law r^2 / (1 + r^2) of the successor design at q = 1 | confirmed | `selector_law_q1` |
| L5 | label swap cancels gains, not offsets | gain clause confirmed: the product of the two assignments' odds is t^4 for all gains (SymPy identity). Offset clause partly refuted: it predicted a product other than t^4 whenever an offset is nonzero, and at \|t\| = 1 the product is 1 = t^4 for every path-attached offset (at C = 2, d_a = 1/50, d_b = 0 among them). Away from \|t\| = 1 it holds: the residual numerator is C^2 (d_a + d_b)(t^2 - t^4) + C^4 d_a d_b (1 - t^4), and the product is 136/9 against 16 at C = 2, t = 2, d_a = 1/50 | `label_swap` |
| L6 | resolution arms | 361/761 (0.4744) at t = 19/20 and 441/841 (0.5244) at t = 21/20, shifts of -0.0256 and +0.0244 | `shift_from_half` |
| L7 | compiled CZ counts of PR 1077 | confirmed on ibm_fez: every replica of e_1 + i e_3 carries 136 CZ, every replica of e_1 + e_3 117, the isolated reference pub one replica of 136, and pair B 149 throughout | `schedules` |

## Findings beyond the predictions

- **Schedules by device.** Equal CZ counts do not show a shared schedule. The record therefore also compares, per
  replica, the ordered sequence of CZ gates in the virtual labels of the replica's initial layout
  (`ordered_skeleton_equal`, with a digest per member):

  | Device | Pair A (e_1 +- i e_3 against e_1 + e_3) | Pair B (e_1 +- i e_26 against e_1 + e_26) |
  |---|---|---|
  | ibm_fez | counts differ (136 against 117), order differs | one count (149), one order |
  | ibm_marrakesh | one count (130), order differs | one count (155), one order |
  | ibm_kingston | one count (130), one order | one count (155), one order |

  Every replica of a member carries one ordered sequence on all three devices. Pair A ran on different schedules on two
  of the three devices; only ibm_kingston ran the complex circuit and its real twin on one schedule.
- **Offsets at equal rates.** At |t| = 1 the two inputs herald at one rate, so each assignment's odds is the reciprocal
  of the other's for any response attached to the physical path. That is why the residual above carries the factor
  t^2 - 1. An offset attached to the input label instead of the path does not swap with the labels, and it breaks the
  identity at |t| = 1 as well (`input_attached_offset_product_at_t1_is_one` is false). The identity is elementary. It
  holds for path-attached offsets alone and says nothing about which kind a device has.
- **Offset scale against the resolution arms.** The real-twin selector contrast of PR 1077 reads +-0.02
  (CASE-approval.md, rule 2). That is a contrast of a different circuit, not a heralded fraction. It is the same order as
  the +-0.025 shift of the resolution arms and small against the 0.3 separation of |t| = 1 and |t| = 2.

## The three requirements against the successor design

| Requirement of the follow-up | Successor design item ([identifiability record](../a5-scalar-mutation-identifiability/README.md#successor-design-proposal)) | Status |
|---|---|---|
| matched compiled schedules | item 1 (circuits and compiled CZ counts, coherent-error audit per amplitude path) | covered in substance; this record shows that a count is not enough: ibm_marrakesh matched the pair-A count and not its order |
| a dark-selector control | none | new: an arm with the selector held dark measures the additive offset that the label swap leaves |
| an independently supplied blinded operator | item 4 (blind arm built independently of the analysis) | covered |

## Scope

- L1 to L6 are exact statements about the ideal encoding. They assume no coherent or differential error beyond the gain
  and offset models.
- L7 reads the retained submitted circuits (`isa.qpy` of the three runs) and their `record.json`. Each CZ is assigned to
  the replica whose physical qubits hold both of its qubits, and the producer requires that no CZ falls outside every
  replica. The ordered sequence is read in the virtual labels of each replica's initial layout. Two sequences that
  differ there can still implement one circuit after routing, so a difference shows two schedules, not two operators.
- The record proposes no hardware job. A successor case still needs the owner's approval
  ([AGENTS.md](../../../AGENTS.md#hardware-services)).

## Replay

    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --check docs/evidence/a5-mutation-label-swap/result.json
    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_mutation_label_swap.py --self-test

The retained record was written on the compute workstation (AMD Ryzen 9 7945HX, WSL), under an interpreter holding the
pins of `requirements.txt` for the packages it imports: Qiskit 2.6.2, SymPy 1.14.0 and the repository's `cd_core`.
`--out` took 1.0 s wall, 4.1 CPU s and 175 MiB. The gates are `core-a5-mutation-label-swap` and
`core-a5-mutation-label-swap-self-test`. The [review record](../../archive/reviews/a5-mutation-label-swap/README.md)
holds the Advisor's findings and their resolution.
