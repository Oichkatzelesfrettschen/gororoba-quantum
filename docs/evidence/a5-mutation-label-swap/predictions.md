# Predictions for the label-swap and schedule check of the scalar-mutation successor

Written before `scripts/a5_mutation_label_swap.py` exists or runs. Notation follows
[the identifiability record](../a5-scalar-mutation-identifiability/README.md): J_t = L^(t)_(e_1) on the cd_core algebra
A_5, x *_t y = (xy + yx)/2 + t (xy - yx)/2. A reference input is e_0, a perpendicular input is e_k with k >= 2, and an
encoding of J_t / C heralds an input x with probability ||J_t x||^2 / C^2.

- L1 (column norms): ||J_t e_0||^2 = ||J_t e_1||^2 = 1 and ||J_t e_k||^2 = t^2 for every k from 2 to 31, at
  t in {1, 2, -2, 1/2, 19/20, 21/20}.
- L2 (shared scale): with equally frequent reference and perpendicular inputs and one scale C shared by both, the
  perpendicular fraction of heralded shots is t^2 / (1 + t^2) for every C in {2, 3, max(1, |t|)}: 1/2 at |t| = 1 and
  4/5 at |t| = 2. The fraction does not depend on C.
- L3 (per-input normalization control): an encoding that normalizes each input column by its own norm gives the
  fraction 1/2 at every t, so the statistic needs the scale shared across inputs, not fixed across t.
- L4 (selector law): L2 equals the selector probability r^2 / (1 + r^2) at q = 1, r = t / q, the first bullet of the
  successor design.
- L5 (label swap): physical paths a and b with multiplicative gains g_a, g_b and the two assignments of reference and
  perpendicular to them give odds whose product is t^4 for all positive g_a, g_b (identity in the symbols). With
  additive offsets d_a, d_b on the heralded rates the product differs from t^4 unless d_a = d_b = 0; at C = 2, t = 2,
  d_a = 1/50, d_b = 0 it is 136/9.
- L6 (resolution arms): the fraction is 361/761 at t = 19/20 and 441/841 at t = 21/20, shifts of about -0.0256 and
  +0.0244 from 1/2.
- L7 (compiled schedules of PR 1077): in the retained ISA circuits of the three pathion complex kernel map jobs, every
  replica of a member carries one CZ count. On ibm_fez the pair-A complex member e_1 + i e_3 carries 136 CZ per
  replica and its real twin e_1 + e_3 117, the isolated reference pub holds one replica of e_1 + i e_3 (136), and the
  pair-B members e_1 +- i e_26 and their twin e_1 + e_26 share one count. No prediction is made for ibm_kingston and
  ibm_marrakesh beyond one count per member.

Falsifiers: a column norm other than 1 or t^2; a fraction that moves with C; a per-input-normalized fraction other than
1/2; a gain product other than t^4; an offset product equal to t^4 with an offset nonzero; replicas of one member with
different CZ counts; fez counts other than 136, 117 and a shared pair-B count.
