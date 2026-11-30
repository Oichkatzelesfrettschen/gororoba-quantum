# SELECT sign network of the hardware rows under the scalar mutations B_t

`result.json` is the output of [`scripts/a5_select_sign_mutation.py`](../../../scripts/a5_select_sign_mutation.py)
`--out`; [predictions.md](predictions.md) holds P1 to P11, written before the first run, and the one deviation the
run found. Notation follows [the scalar-mutation record](../a5-scalar-mutation/README.md): x *_t y = (xy + yx)/2 +
t (xy - yx)/2 on the 32-dimensional cd_core algebra A_5, B_t = (R^32, *_t), L^(t)_x y = x *_t y, and
S = diag(-1, 1, ..., 1) negates the real coordinate. The grid is t in {1/3, 1/2, 2, 3, -1/2, -1, -3}. For a two-term
operand e_i + tau e_j, m = i XOR j, K = L_i^T (tau L_j), and the SELECT table T_a(x) is the sign of e_(m_a) *_t e_x with
m_0 = i and m_1 = j. Findings-ledger row A5-726 carries the result; [the review record](../../archive/reviews/a5-select-sign-mutation/README.md) holds the red-team and review findings.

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
- For the 465 unit pairs and the 2 twins (467 operands; the 6 primary hardware operands are unit pairs), sign(K^(t)) equals A_5's at t > 0 and S sign(K) S at t < 0, which
  flips exactly the entries (m, 0) and (0, m), the two members of the XOR pair {0, m}; the aligned-pair count, and for
  the hardware operands the fmpq_mat nullity of L^(t)_x (0, 4, 4, 8, 12, 12, twins 4 and 12), is A_5's at every t (P4).
- `select_lcu.joint_select_signs(32, i, j)`, the table the circuits apply, equals T_0, T_1 of B_t on all 64 entries
  at every t > 0 and differs on exactly 60 at every t < 0, agreeing only at x = 0 and x = m_a (P5).
- The twin relation of A5-606, s_twin(x) = -s_primary(x XOR 16), holds at t > 0 and fails at t < 0 on exactly the
  states 0, m, 16 and m XOR 16 (P6).
- The law of every two-term member circuit follows in closed form from two sign sources, the SELECT table and the K
  signs of the orientation oracle: the amplitude at output label o and selector s is
  (T_0(i ^ o) O(i ^ o) + (-1)^s tau T_1(j ^ o) O(j ^ o)) / (2 sqrt n), for n input labels. With A_5's signs it
  reproduces the recorded ideal law of all 348 two-term members of the five retained IBM records within 1e-12 (P7):
  24 of the ibm_fez kernel map, 65 of each coset map (ibm_fez, ibm_marrakesh) and 97 of each parallel coset map
  (ibm_fez, ibm_kingston), the skeleton, cocycle-free, single-flip, readout-flip, repeat and isolated-reference members
  included (one isolated reference per record, the member's circuit alone on one region); the 15 four-term blocks of
  each parallel record are excluded by name.
- The B_t design, both sign sources taken from B_t, reads A_5's law exactly for every member at every t > 0, and for
  every member with a signed SELECT at every t < 0 as well, because the gauge negates T_a outside {0, m_a} and the
  oracle at the upper member m, so the two amplitude terms of each output change by one common sign (P8). The
  cocycle-free controls depart from P8 at t < 0 (predictions.md, "Deviation"): their SELECT carries no algebra signs,
  so the oracle's flip at m stands alone and the law moves in the bins i and j, on the 4 cocycle-free members of the
  kernel map and on the 2 of 8 in each coset map whose block holds those labels.
- The smallest structural reason, read off the closed form and checked by the producer: with the oracle built from the
  same table as the SELECT, the relative sign of the two amplitude terms at an output is +-1 when the selector-0 input
  is the upper member of its XOR pair, and +- K[k, k ^ m] K[k ^ m, k] when it is the lower member, so the law of a
  signed member depends only on the alignment bits of the XOR pairs it addresses (16 for the full map; and on the flip
  of a single-flip member). The producer computes every signed member's law a second time from the alignment bits alone
  and requires equality with the closed form for A_5 and every B_t table, and one flipped alignment bit moves each law. Any diagonal
  sign gauge of the left multiplications conjugates K by a diagonal sign matrix and leaves those bits unchanged; S is
  one such gauge. The B_t table depends on t only through its sign (P2), and the grid holds both signs, so P8 holds for
  every t != 0. The B_t design is the sign-only design: it
  applies signed permutations, not a block encoding of L^(t), whose entries have magnitudes 1 and |t| (A5-688).
- The comparison has power (P9): the B_t table in the SELECT with A_5's oracle changes the law of every signed member
  exactly in its output bins labeled i or j, and leaves a block that holds neither label unchanged (it moves 19 of 19
  signed kernel-map members, 15 of 57 in each coset map and 23 of 89 in each parallel map); a one-entry flip of T_1 moves every signed member's law away from its ideal;
  and the plain closed form departs from every recorded cocycle-free and single-flip member, which their own variant
  reproduces.

Double precision, the build-evidence class:

- Every two-term member of the five records, cut from `isa.qpy` to each of its replica regions, has a noiseless
  Statevector law within 1e-9 of its recorded ideal: 116 member regions of the kernel map, 1089 and 705 of the coset
  maps, 1633 and 1537 of the parallel maps, 5,080 in all, the skeleton and the five isolated references included
  (P10). The cut refuses a gate that crosses the region's boundary, a register bit written twice and a gate after a
  measurement; none occurs. So the compiled circuits realize the laws of the logical circuits. A law fixes the
  alignment bits of K, not the sign table itself (structural reason above), so this comparison holds the compiled
  circuits to every table with A_5's alignment bits, the B_t tables of P5 among them.
- The Tuna-17 coin series records its ideal contrasts as the Statevector of the routed circuit rounded to the pi/36
  grid. They carry the closed-form sign of A_5 and of every B_t of the grid on every bin of ba, bb, b0 and xor_ba, within
  0.01 (P11). The xor_ba contrasts are -1 on all eight bins, so they carry no bin-order information. The record has no isa.qpy; the cQASM files and the 32-outcome arm laws of cases.json were not compared
  here, so the Tuna-17 side of the record checks the case's ideal contrasts, not its compiled circuits.

## Consequence for the hardware rows

The sign network that A5-180 and A5-184 read is A_5's for every B_t with t > 0, as a sign table, and is A_5's up to
the gauge S at t < 0. The laws of the signed readings (operands, twins, single flip, readout twins, repeats) are those
of every sign-only B_t design with t != 0, so these runs cannot tell A_5 from any B_t with t != 0 when each algebra's
circuit is built by the same rule from its own signs. The circuit that ran is A_5's: a B_t table placed in its SELECT
under A_5's oracle reads differently at t < 0, in the bins labeled i and j (P9a), so the runs separate the A_5 design
from that mixed circuit, not A_5 from B_t. The cocycle-free controls
of the kernel map and coset maps separate t > 0 from t < 0 only through the orientation oracle, which is design data
built from the algebra's K, not an algebra reading. Nullities are shared for t != 0 by A5-684.

Scope and limits:

- The grid is seven values of t. P2 covers every t: the monomial form is exact, so the sign statements hold for every
  t > 0 and every t < 0. The law statements were computed at the grid points; for the signed members they hold at
  every t != 0 by the alignment-bit argument above, and the cocycle-free departure holds at every t < 0 by the same
  expansion, since the B_t tables depend on t only through its sign.
- P10 compares the compiled circuits with the recorded ideals in double precision; no noise model enters.
- The four-term blocks and the complex Garnet operands lie outside this record.

## Commands

    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --out docs/evidence/a5-select-sign-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --check docs/evidence/a5-select-sign-mutation/result.json
    "$PYTHON" -B -W error scripts/a5_select_sign_mutation.py --self-test
    "$PYTHON" -B -W error -O scripts/a5_select_sign_mutation.py --self-test

The record takes about 12 s and 0.3 GB on the compute workstation (python-flint, Qiskit 2.6.1). The self-test runs
11 controls, each passing on the record input and failing on its mutant: the mutant product convention, the gauge
sign at t = -3, t = 2 against t = -3, the B_t table at t = -3 against the columns of L^(-3) (the t = 3 table as the
mutant), the closed form under the mutant table, the flip member against the plain table, the alignment-bit law
against one flipped alignment bit, the B_t design against the B_t SELECT with the A_5 oracle, a coset block against a
one-entry flip, the compiled arms against swapped arms, and the Tuna-17 contrasts against one flipped recorded bin.
`tests/gororoba_quantum/test_a5_select_sign_mutation.py` holds the bounded checks.
