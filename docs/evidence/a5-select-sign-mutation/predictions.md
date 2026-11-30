Written 2026-11-29 before the first run of `scripts/a5_select_sign_mutation.py` (pool row MATH-303 of the
infrastructure handoff). Notation follows [the scalar-mutation record](../a5-scalar-mutation/README.md): A_5 is the
32-dimensional cd_core algebra, x *_t y = (xy + yx)/2 + t (xy - yx)/2, B_t = (R^32, *_t), L^(t)_x y = x *_t y,
D_t multiplies the real coordinate by t, and S = diag(-1, 1, ..., 1) negates the real coordinate. The grid is
t in {1/3, 1/2, 2, 3, -1/2, -1, -3}. The hardware operands are the two-term operands e_i + tau e_j of the retained IBM
kernel map, coset map and parallel coset runs and of the Tuna-17 coin series: the six of `pathion_kernel_map.OPERANDS`
and the two twins e17 - e10 and e17 - e2. For an operand, m_0 = i, m_1 = j and m = i XOR j; T_a(x) is the sign of
e_(m_a) *_t e_x, the SELECT sign table the circuits apply, and K = L_i^T (tau L_j). Each line states the predicted
outcome, its mechanism and what refutes it.

- P1 (independent product): a doubling product (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)) written in the producer,
  importing nothing from cd_core, gives e_p e_q = cd_core.cd_sign(32, p, q) e_(p XOR q) for all 1024 pairs; the
  convention (ac - conj(d) b, ad + b conj(c)) disagrees on some pair. Refuted by one disagreeing pair under the first
  convention, or by full agreement under the second.
- P2 (monomial form): for all p, q in 0..31, e_p *_t e_q = c t^d e_(p XOR q) with c = cd_sign(32, p, q), d = 0 when
  p = 0, q = 0 or p = q, and d = 1 otherwise. Mechanism: distinct imaginary units anticommute, so the symmetric part
  vanishes; the real unit and a square are symmetric. The product is affine in t, so its values at t = 0 and t = 1
  decide the form for every t. Refuted by one pair with both parts nonzero or with d off this rule.
- P3 (pattern of L): for the 31 units and the hardware operands, sign(L^(t)_x) = sign(L_x) entrywise at every t > 0
  of the grid, and sign(L^(t)_x) = -S sign(L_x) S at every t < 0, which differs from sign(L_x). Mechanism: A5-693,
  L^(t)_x = t D_t^-1 L_x D_t^-1, and sign(D_t) = S for t < 0. So the t > 0 patterns equal A_5's and the t < 0
  patterns are A_5's up to the diagonal gauge S and a global sign. Refuted by one entry.
- P4 (pattern of K): for the 465 unit pairs (tau = 1) and the hardware operands, sign(K^(t)) = sign(K) at t > 0 and
  sign(K^(t)) = S sign(K) S at t < 0, which flips exactly the two entries (m, 0) and (0, m), both members of the one
  XOR pair {0, m}; the number of aligned pairs is A_5's at every t of the grid, and for the hardware operands it equals
  the nullity of L^(t)_x (fmpq_mat rank). Refuted by another flip count, a changed aligned count or a rank mismatch.
- P5 (builder tables): `select_lcu.joint_select_signs(32, i, j)` equals the table T_0, T_1 of B_t on all 64 entries
  at every t > 0, and differs from it on exactly 60 entries at every t < 0 (all x outside {0, m_a}). Refuted by another
  count.
- P6 (A5-606 twin relation): s_twin(x) = -s_primary(x XOR 16) holds on all 32 states for (e17 - e2, e1 + e18) and
  (e17 - e10, e1 + e26) at every t > 0, and fails on exactly 4 states at every t < 0, the states 0, m, 16 and
  m XOR 16, because S flips both pairs at {0, m} and m = 19 (resp. 27) for twin and primary alike. Refuted by another
  count.
- P7 (closed-form laws and the retained ideals): the law of each retained member circuit follows in closed form from
  its operand, its labels and two sign sources, the SELECT table and the K signs of the orientation oracle; the
  amplitude at output label o and selector s is (T_0(i^o) O(i^o) + (-1)^s tau T_1(j^o) O(j^o)) / (2 sqrt n), with n
  the number of input labels. With A_5's signs (from the P1 product) the closed form equals the recorded ideal law of
  every two-term member of the five retained IBM records (kernel map 2026-11-06T183538.809814Z, coset maps
  2026-11-06T201037.234804Z and 2026-11-06T200832.558771Z, parallel coset maps 2026-11-07T042521.359670Z and
  2026-11-07T042346.084449Z) within 1e-12, the cocycle-free and single-flip members included; the four-term blocks
  `ftb_*` lie outside the two-term formula and are excluded by name.
- P8 (every B_t design reads the A_5 law): with both sign sources taken from B_t (the B_t design built by the same
  rule), the closed-form law equals A_5's exactly, in rationals, for every member and every t of the grid, t < 0
  included. Mechanism: at t < 0 the gauge of P3 negates T_a outside {0, m_a} and the oracle at the upper member m, so
  at each output label the two amplitude terms change by one common sign. Refuted by one member and t with a different
  law.
- P9 (the comparison has power): (a) with the B_t table in the SELECT and A_5's K signs in the oracle, t < 0, the law of
  every kernel-map and coset-block member that has a signed SELECT differs from A_5's in exactly the output bins whose
  label is i or j (for a block, those of its output labels);
  (b) negating one SELECT entry T_1(x) at one x outside {0, j} moves the law of every member with that x among its
  inputs, so the one-entry sign-flip mutant differs from the recorded ideal; (c) the A_5 closed form differs from the
  recorded cocycle-free and single-flip members, and their own variant reproduces them. Refuted by a mutant law equal to
  the ideal.
- P10 (compiled circuits): every two-term member of the five IBM records, cut from `isa.qpy` to each replica region,
  has a noiseless law within 1e-9 of its recorded ideal (double precision, the build-evidence class, apart from the
  exact claims). Refuted by one region with a larger departure.
- P11 (Tuna-17 coin series, A5-184): the retained `ideal_c` of the coin templates ba, bb, b0 and xor_ba (Statevector of
  the routed circuit rounded to the pi/36 grid, `results/quantum_inspire/cases/pathion_coset_coin_tuna_17`) carries
  the sign of the closed-form c(y) of A_5 and of every B_t of the grid on every bin where that c is nonzero, and departs
  from it by less than 0.01. Refuted by one bin.

Outcome rule: the record passes only when every prediction holds; a failed prediction stays in this file and the
README reports it as the finding.

## Deviation found on the first run

Recorded 2026-11-29 after the first complete run; the predictions above keep their text.

- P8 fails on the cocycle-free controls. Every member with a signed SELECT reads A_5's law for every t of the grid, as
  predicted. The cocycle-free members (`kmap_xor_*`, `cmap_xor_*`), whose SELECT carries no algebra signs, read the
  oracle alone: at t < 0 the B_t oracle negates the upper member m of the pair {0, m}, the SELECT has no sign that
  cancels it, and the law moves in the output bins i and j. The kernel map moves on 4 of its 4 cocycle-free members;
  each coset map moves on the 2 members of the block whose output labels hold i and j, of 8; the Tuna-17 control
  xor_ba holds neither label and keeps its contrasts. At t > 0 every member, cocycle-free ones included, reads A_5's
  law. The record states this pattern (`cocycle_free_moved_at_negative_t`, and `cocycle_free_changed_labels_as_expected`, which counts the members whose
  changed labels are exactly their labels among i and j, none for a block that holds neither).
- Three defects of the first draft of the producer were fixed before any prediction was scored: the Jordan column at
  t = 0 vanishes for distinct units, the fmpq_mat rank needs fmpq entries, and the complemented readout twins are read
  back through their complement before their bins are named. One validation line required the S gauge at t > 0, which
  P4 does not state; it was corrected to P4's text.
