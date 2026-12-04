# Predictions for the chi_8 transport of the Iso -> N- identification to Iso -> N+

Written before `iso_np_chi8_transport.py` exists or runs. What was read first, and no more: the file list of
[iso-induced-slice-map](../iso-induced-slice-map/), its README and `transport.json` (P8: G_ip = diag(r) G_im diag(c)
for two sign vectors, found by comparing the two retained maps), the keys of `induced-ip.json`, line 226 of
`map-ip-qi.sing`, and the first lines of `diff map-im-qi.sing map-ip-qi.sing`, which showed sign changes in single
entries of F and FH at unchanged positions. No frame product, Pfaffian or sign vector was computed.

## Setting

D = diag(chi_8(k)) and the slice map P (s -> a signed permutation with sigma = (4 5)(7 8)) are those of
[A5-742](../w8-np-chi8-transport/README.md): C(D z) = D C(z) D, D z_0(N-) = z_0(N+), D carries the Iso closure ideal
onto itself, and P^*(J_Iso(N+)) = J_Iso(N-) for the germs at line 226 of the two Iso scripts (its T3 and T7).
[A5-743](../iso-nm-induced-map/theorem.md) is the induced-map theorem at N- under the germ hypothesis, which
[A5-744](../iso-nm-germ-equality/README.md) proves. Both Iso scripts build one chart C(s) on the weight slice and two
constant frames, F (weight) and FH (header); the weight generators PF_q are the 4-Pfaffians of
W = det(B) D + X^T adj(B) X in the frame F, and the header generators H_j those of N_H in the frame FH.

## Predictions

- **N1 (chart).** C_ip(P s) = D C_im(s) D on all 105 assignments of map-im-qi.sing and map-ip-qi.sing, with P read
  from the A5-742 record. Expected differing entries: 0.
- **N2 (weight frame).** Q = F_im^-1 D F_ip is a constant diagonal matrix with entries +1 and -1. Then
  T_ip(P s) = Q T_im(s) Q, W_ip(P s) = Q_K W_im(s) Q_K on the nine kernel indices, and for every quadruple q
  PF_q(N+)(P s) = w_q PF_q(N-)(s) with w_q the product of the four diagonal signs. Expected: 126 of 126 identities
  as polynomials over Q(i), computed from the scripts and not from Q. Falsifier: an off-diagonal entry of Q or a
  quadruple whose two sides differ; the fallback statement is then the compound matrix of Q, and N5 is not applicable.
- **N3 (header frame).** Q_H = FH_im^-1 D FH_ip is diagonal with entries +1 and -1, and for the 17 header
  quadruples H_j(N+)(P s) = u_j H_j(N-)(s) with u_j the product of the four signs. The two scripts list the same 17
  header quadruples and select the same 17 weight quadruples (`selected_header`, `selected_weight` of the two
  induced records).
- **N4 (germ at N+).** J0(N+) = (s5, s7, s8, s4^2 + 4 s3 s6 + 4 s1 s9) equals the ideal of line 226 of
  map-ip-qi.sing, by both inclusions with polynomial cofactors over Q(i), and P^*(J0(N+)) = J0(N-) =
  (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) generator by generator up to units. With A5-744 and T3 of A5-742 this makes
  J0(N+) the ideal of the Iso closure on the N+ weight slice at z_0(N+): a deduction, since D carries the closure
  ideal onto itself and the slice onto the slice.
- **N5 (induced map at N+).** Applying the ring isomorphism P^* to the N- statement
  [H_j] = sum_k Lm_im[k, j] [PF_(sel k)] gives Lm(N+)[k, j] = w_(sel k) Lm_im[k, j] u_j. Expected: this matrix equals
  the inverse transpose of the retained map of `induced-ip.json` on 289 of 289 entries. The sign vectors
  (w_(sel k)) and (u_j) equal `rows` and `header_signs` of transport.json up to one common sign: a prediction of
  retained data that this computation does not read before it compares.
- **N6 (what transports).** Parts U, L and G of the N- theorem transport by the linear isomorphism (D, P): the
  N+ header slice is the D-image of the N- header slice when N3 holds, so the N+ identification needs no new
  certificate. This is a deduction and is recorded as such; the N+ lift identities are the P^*-images of the 17
  certified N- identities (A5-731), with the same cofactors transported.

## Controls (each must fail at the named item)

- **K1, identity chart:** P replaced by the identity: N1 fails.
- **K2, chi_4 in place of chi_8:** N1 fails (A5-742: chi_4 fixes z_0(N-)).
- **K3, sigma without the transposition (7 8):** N1 fails.
- **K4, one sign of F_ip flipped in one column:** Q stays diagonal with one sign changed, so N2 changes only in
  the quadruples through that column and N5 fails in the rows that use it.
- **K5, the sign vector of N5 with one entry negated:** the comparison with the retained map fails in one row.
- **K6, J0(N-) used at N+** (s4 in place of s5): N4 fails, since s4 is not in the line-226 ideal of N+.
