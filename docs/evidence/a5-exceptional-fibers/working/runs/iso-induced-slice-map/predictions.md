# Predictions for the Iso induced slice map

Written before the producer `iso_induced_slice_map.py` exists. The construction is that of A5-598 (E8-bar), A5-644
(same-sign X) and A5-724 (W8), applied to Iso -> N- and Iso -> N+ with 17 generators and 68 weight-slice quadrics
(the counts of `weight_slice_fiber_relations.EXPECTED_COUNTS` and the Hilbert data (5, 23) of A5-059).

## Observed before this file

- A scratch run of the map stage of Iso -> N- over Q(i) (the W8 module's `stage` with the source rebound to `iso`)
  printed `header_outside_span 0`, `lift_residual 0`, `lift_shape 17 17 0`, `lift_determinant_nonzero 1` and
  `control_nonmember_residual 1` in 2 s. P1 is therefore a prediction only for Iso -> N+.
- The canonical headers `working/build/inputs/p32009-r10754/iso-nm.sing` and `iso-np.sing`, and their 32029
  counterparts, share the slice ring (t2..t7) and the one equation J. Their 17 header generators agree up to sign
  with no slice variable negated: G_nm[j] = c_j G_np[j] with c_j = -1 for j = 6 to 15 and +1 otherwise, at both
  primes. This is the `NEGATED` set of `a5-char0-transfer/quadric_lift.py`. Three further variable flips,
  (t2, t4, t6), (t2, t5, t7) and (t4, t5, t6, t7), also carry the header onto itself up to generator signs.

## Header files and their conventions

- 32009: `working/distribute/out/a5-iso-d4/iso_p1/d2/relations-upto-d2.rel` and 32029:
  `working/distribute/out/a5-p2-iso/iso_p2/d2/relations-upto-d2.rel`. The `header-pair` rows of
  `witnesses.jsonl` equate their run headers with the canonical `iso-np` header, so their y_j stands for G_np[j].
- 32057: `third-prime/relations/iso-nm/d2/relations-upto-d2.rel`, whose receipt names the input
  `third-prime/inputs/p32057-r8059/iso-nm.sing`, so its y_j stands for G_nm[j].
- The header ideal of a cell at a prime is the file itself when the conventions agree and its image under
  y_j -> c_j y_j otherwise.

## Predictions

- P1 (map stage, Q(i), Iso -> N+): the 17 selected header Pfaffians lie in the span of the 17 weight-slice generators
  modulo J + m I (`header_outside_span 0`, `lift_residual 0`); the lift is 17 x 17, constant and invertible; the
  non-member control leaves a nonzero residual.
- P2 (relations, Q(i), both cells): 68 relations whose digest equals the retained weight-slice record, with the
  retained selection.
- P3 (high-weight test, Q(i), both cells): no high-weight part of a header Pfaffian lies outside J + m I.
- P4 (Iso -> N-, three primes): the transported ideal G(K_w) and the header ideal of the cell reduce to zero in both
  directions at (32009, 10754), (32029, 9115) and (32057, 8059); G(K_w) has 68 minimal generators, dimension 5 and
  multiplicity 23.
- P5 (Iso -> N+, three primes): the same with the N+ conventions.
- P6 (convention control): at each prime and cell, the header file under the other convention (c applied where it is
  omitted, or omitted where it is applied) leaves nonzero remainders in both directions.
- P7 (controls): every reduction at the other root of -1 leaves nonzero remainders in both directions; the identity,
  perturbed and swapped controls of each check script are nonzero.
- P8 (hypothesis, weaker): G_ip = diag(r) G_im diag(c) for one sign vector r, as for W8; then the N+ checks add no
  ideal-level test beyond the N- ones.

Falsifiers: a nonzero `header_outside_span` or `lift_residual`; a singular lift; a relation digest other than the
retained one; a nonzero remainder in a check; a zero remainder in a control. If P4 holds and P5 fails, the sign
vector c does not carry the header frames onto each other: a finding about the transport, not a failure of the map.
If P6 passes at a prime (both conventions reduce to zero), the quadrics do not see c and the sign test is void there.
