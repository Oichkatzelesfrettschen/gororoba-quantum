# Predictions for the W8 induced slice map

Written before the producer `w8_induced_slice_map.py` exists or runs. The construction is that of A5-598 (E8-bar) and
A5-644 (same-sign X), applied to W8 -> N- and W8 -> N+ with 24 generators and 144 weight-slice quadrics (A5-421,
A5-474, A5-475).

- P1 (map stage, Q(i), both basepoints): the 24 selected principal 4-Pfaffians of the header frame, restricted to the
  weight slice, lie in the span of the 24 weight-slice generators modulo J + m I (`header_outside_span 0`,
  `lift_residual 0`). The lift is a 24 x 24 matrix of degree 0 with nonzero determinant, the pivot Pfaffians are units
  at the origin, and the non-member control `HP[1] + s2` leaves a nonzero residual.
- P2 (relations, Q(i)): the weight-slice relation run returns 144 relations whose digest equals the retained
  weight-slice record, with the retained selection.
- P3 (high-weight test, Q(i)): no high-weight part of a header Pfaffian lies outside J + m I.
- P4 (N-, three primes): at (32009, 10754), (32029, 9115) and (32057, 8059) the transported ideal G(K_w) and the
  retained header quadric ideal K2 reduce to zero in both directions; G(K_w) has 144 minimal generators, dimension 6 and
  multiplicity 50.
- P5 (N+, three primes): no header relation file of W8 -> N+ is retained. The header ideal at N+ is the image of the
  N- header ideal under y_j -> c_j y_j with c the `G_signs` of the W8 sign-isomorphism rows of
  `witnesses.jsonl` (A5-025, A5-013). G(K_w) at N+ equals that image in both directions at the three primes.
- P6 (controls): every reduction at the other root of -1 leaves nonzero remainders in both directions, and the
  identity, perturbed and swapped controls of each check script are nonzero.

Falsifiers: a nonzero `header_outside_span` or `lift_residual`; a singular lift; a relation digest other than the
retained one; a nonzero remainder in a check; a zero remainder in a control. If P5 fails while P4 holds, the sign vector
of `witnesses.jsonl` does not carry the header frames onto each other, which is a finding about the transport and not
a failure of the map.
