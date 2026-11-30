# SELECT sign network of the hardware rows under the scalar mutations B_t

`result.json` is the output of [`scripts/a5_select_sign_mutation.py`](../../../scripts/a5_select_sign_mutation.py)
`--out`; [predictions.md](predictions.md) holds P1 to P11, written before the first run, and the one deviation the
run found. Notation follows [the scalar-mutation record](../a5-scalar-mutation/README.md): x *_t y = (xy + yx)/2 +
t (xy - yx)/2 on the 32-dimensional cd_core algebra A_5, B_t = (R^32, *_t), L^(t)_x y = x *_t y, and
S = diag(-1, 1, ..., 1) negates the real coordinate. The grid is t in {1/3, 1/2, 2, 3, -1/2, -1, -3}. For a two-term
operand e_i + tau e_j, m = i XOR j, K = L_i^T (tau L_j), and the SELECT table T_a(x) is the sign of e_(m_a) *_t e_x with
m_0 = i and m_1 = j. Findings-ledger row A5-726 carries the result.

## What the record establishes

Exact (Python int and Fraction; fmpq_mat ranks):

- The product comes from a doubling product written in the producer, (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)),
  which agrees with `cd_core.cd_sign` on all 1024 unit pairs; the convention (ac - conj(d) b, ad + b conj(c)) disagrees
  on 318 (P1).
- Every basis product is a signed monomial: e_p *_t e_q = cd_sign(p, q) t^d e_(p XOR q), with d = 0 for p = 0, q = 0 or
  p = q and d = 1 on the other 930 pairs (P2). The product is affine in t, so the values at t = 0 and t = 1 decide this
  for every t, and the grid values match the affine form.
- For the 31 units and the 8 hardware operands, sign(L^(t)_x) equals A_5's at every t > 0 of the grid, and equals
  -S sign(L_x) S, never A_5's, at every t < 0 (P3). This is the sign of the congruence L^(t)_x = t D_t^-1 L_x D_t^-1
  of A5-693, since sign(D_t) = S for t < 0.
- For the 465 unit pairs and the 8 hardware operands, sign(K^(t)) equals A_5's at t > 0 and S sign(K) S at t < 0, which
  flips exactly the entries (m, 0) and (0, m), the two members of the XOR pair {0, m}; the aligned-pair count, and for
  the hardware operands the fmpq_mat nullity of L^(t)_x (0, 4, 4, 8, 12, 12, twins 4 and 12), is A_5's at every t (P4).
- `select_lcu.joint_select_signs(32, i, j)`, the table the circuits apply, equals T_0, T_1 of B_t on all 64 entries
  at every t > 0 and differs on exactly 60 at every t < 0, all x outside {0, m_a} (P5).
- The twin relation of A5-606, s_twin(x) = -s_primary(x XOR 16), holds at t > 0 and fails at t < 0 on exactly the
  states 0, m, 16 and m XOR 16 (P6).
- The law of every two-term member circuit follows in closed form from two sign sources, the SELECT table and the K
  signs of the orientation oracle: the amplitude at output label o and selector s is
  (T_0(i ^ o) O(i ^ o) + (-1)^s tau T_1(j ^ o) O(j ^ o)) / (2 sqrt n), for n input labels. With A_5's signs it
  reproduces the recorded ideal law of all 343 two-term members of the five retained IBM records within 1e-12 (P7):
  23 of the ibm_fez kernel map, 64 of each coset map (ibm_fez, ibm_marrakesh) and 96 of each parallel coset map
  (ibm_fez, ibm_kingston), the cocycle-free, single-flip, readout-flip and repeat members included; the 15 four-term
  blocks of each parallel record are excluded by name.
- The B_t design, both sign sources taken from B_t, reads A_5's law exactly for every member at every t > 0, and for
  every member with a signed SELECT at every t < 0 as well, because the gauge negates T_a outside {0, m_a} and the
  oracle at the upper member m, so the two amplitude terms of each output change by one common sign (P8). The
  cocycle-free controls depart from P8 at t < 0 (predictions.md, "Deviation"): their SELECT carries no algebra signs,
  so the oracle's flip at m stands alone and the law moves in the bins i and j, on the 4 cocycle-free members of the
  kernel map and on the 2 of 8 in each coset map whose block holds those labels.
- The comparison has power (P9): the B_t table in the SELECT with A_5's oracle changes the law of every signed member
  exactly in its output bins labeled i or j, and leaves a block that holds neither label unchanged; a one-entry flip of T_1 moves every signed member's law away from its ideal;
  and the plain closed form departs from every recorded cocycle-free and single-flip member, which their own variant
  reproduces.

Double precision, the build-evidence class:

- Every two-term member of the five records, cut from `isa.qpy` to each of its replica regions, has a noiseless
  Statevector law within 1e-9 of its recorded ideal: 110 member regions of the kernel map, 1088 and 704 of the coset
  maps, 1632 and 1536 of the parallel maps (P10). So the compiled circuits apply the sign tables of the logical
  circuits, and with P5 and P8 those are the tables and laws of every B_t with t > 0.
- The Tuna-17 coin series records its ideal contrasts as the Statevector of the routed circuit rounded to the pi/36
  grid. They carry the closed-form sign of A_5 and of every B_t of the grid on every bin of ba, bb, b0 and xor_ba, within
  0.01 (P11). The record has no isa.qpy; the cQASM files were not simulated here.

## Consequence for the hardware rows

The sign network that A5-180 and A5-184 read is A_5's for every B_t with t > 0, as a sign table, and is A_5's up to
the gauge S at t < 0. The laws of the signed readings (operands, twins, single flip, readout twins, repeats) are those
of every B_t design with t != 0, so these runs cannot tell A_5 from any B_t with t != 0. The cocycle-free controls
of the kernel map and coset maps separate t > 0 from t < 0 only through the orientation oracle, which is design data
built from the algebra's K, not an algebra reading. Nullities are shared for t != 0 by A5-684.

Scope and limits:

- The grid is seven values of t. P2 covers every t: the monomial form is exact, so the sign statements hold for every
  t > 0 and every t < 0, while the law statements were evaluated at the grid points.
- P10 compares the compiled circuits with the recorded ideals in double precision; no noise model enters.
- The four-term blocks and the complex Garnet operands lie outside this record.

## Commands

    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --out docs/evidence/a5-select-sign-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --check docs/evidence/a5-select-sign-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_select_sign_mutation.py --self-test

The record takes about 12 s and 0.3 GB on the compute workstation (python-flint, Qiskit 2.6.1). The self-test runs
10 controls, each passing on the record input and failing on its mutant: the mutant product convention, the gauge
sign at t = -3, t = 2 against t = -3, the B_t table at t = -3, the closed form under the mutant table, the flip member
against the plain table, the B_t design against the B_t SELECT with the A_5 oracle, a coset block against a one-entry
flip, the compiled arms against swapped arms, and the Tuna-17 contrasts against one flipped recorded bin.
`tests/gororoba_quantum/test_a5_select_sign_mutation.py` holds the bounded checks.
