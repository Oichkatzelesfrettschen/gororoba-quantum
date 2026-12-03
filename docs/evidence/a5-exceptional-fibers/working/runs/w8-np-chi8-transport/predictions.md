# Predictions for the chi_8 transport of W8 -> N- to W8 -> N+ (MATH-327)

Written before `w8_np_chi8_transport.py` exists or runs. No exploratory run precedes this file; every value below is
read from the retained sources named in each item or derived by hand from them.

## Setting

D = diag(chi_8(k)), k = 1..15, with chi_8(k) = (-1)^popcount(k & 8): +1 on z_1..z_7 and -1 on z_8..z_15
([A5-734](../../../structure/README.md)). D is a real orthogonal involution of C^15. It acts on the physical
coordinates y_k, y_(16+k) of z_k = y_k + i y_(16+k) by one sign each, so it maps real arcs to real arcs and
Hermitian complements to Hermitian complements. A5-741 proves the two-sided real-limit statement for W8 -> N- at
z_0(N-). The transfer to N+ needs D on the whole germ (the closure ideal, the rank-open locus and the retained
chart), not on the basepoint alone, which is all A5-734 covers.

## Predictions

- **T1 (equivariance, every z).** D C_k D = chi_8(k) C_k for each of the 15 basis matrices C_k of
  `weight_slice_fiber_relations._c_basis()`, so C(D z) = D C(z) D for every z in C^15: rank C(D z) = rank C(z) and
  ker C(D z) = D ker C(z). Expected failures: 0 of 15.
- **T2 (basepoint).** D z_0(N-) = z_0(N+) exactly (A5-734, recomputed here).
- **T3 (global closure ideals).** In the split coordinates z'_k = i^(-popcount(k)) z_k of the strata record
  ([a5-strata-regularity](../../../../a5-strata-regularity/README.md)), D acts by the same signs:
  (u', mu', v') -> (u', -mu', -v'), so s = u' + v' and d = u' - v' are exchanged. Predicted from the closure table:
  D maps the ideal of W8 (mu' = eta(s) = eta(d) = 0) onto itself, Iso (mu' = 0, isotropic) onto itself, N_- onto
  N_+ and N_+ onto N_-, and X_+ onto X_- and X_- onto X_+. Each image generator reduces to 0 modulo a standard
  basis of its target, in both directions. Binding: the boundary points of N- and N+ (split coordinates of
  `nullity16-basepoints-result.json`) lie in V(N_-) and V(N_+).
- **T4 (W8 orbit).** By A5-366 the nullity-8 orbits inside the W8 closure are W8 and Iso. With T1 and T3, D maps
  the W8 orbit onto itself: it preserves the W8 closure, the Iso closure and the rank. This is a deduction and
  is not computed.
- **T5 (slice map).** Hypothesis, not assumed: D carries the N- weight slice onto the N+ weight slice. The
  reason is that D commutes with the g_2 derivations and the scaling and negates the boost, so it carries the
  torus of N- to the torus of N+ with the third weight negated. If so, D n_k(N-) lies in the span of the nine N+
  normal vectors for every k, and the coordinate map s -> P s is a monomial matrix over Q(i). Its permutation
  exchanges s4 with s5 and s7 with s8 and fixes the others; this is read from A5-475 ("s4, s5 and s7, s8
  exchanged at N+") and from line 226 of map-wm-qi.sing and map-wp-qi.sing. The nonzero entries are not
  predicted. Falsifier: some D n_k(N-) outside the N+ normal span. The record then states the transfer
  intrinsically, as Gamma_0(N+) = D Gamma_0(N-), and the retained-chart items T6 to T8 are not applicable.
- **T6 (retained chart).** C_wp(P s) = D C_wm(s) D on all 105 assignments of the retained W8 scripts
  ([map-wm-qi.sing, map-wp-qi.sing](../w8-induced-slice-map/)). map-wp-qi.sing equals C(z_0(N+) + sum s_k n_k(N+))
  of build_slice("N+") on all 105 entries, the binding that w8_nm_real_limits.py checks at N-.
- **T7 (germs).** P^*(J_W8(N+)) = J_W8(N-) as ideals over Q(i), with J_W8 taken from line 226 of the two W8
  scripts, and P^*(J_Iso(N+)) = J_Iso(N-), with J_Iso taken from line 226 of map-im-qi.sing and map-ip-qi.sing in
  [iso-induced-slice-map](../iso-induced-slice-map/). Both inclusions hold, by reduction modulo standard bases.
- **T8 (transported arcs).** The arcs a, b, c of A5-741, mapped by P, have J_W8(N+) = 0 on the arc, at least one
  Iso generator of N+ nonzero on the arc, and rank C_wp 6 at r = 0 and 10 at r = 3/7.
- **T9 (limits in the N+ chart, components included).** The leading coefficients of the 24 selected Pfaffians of
  W(N+), from the first 149 lines of map-wp-qi.sing and its `selected` line, satisfy all 144 relations of
  relations-wp-qi.log. minAssGTZ over Q(i) returns two primes, of degrees 20 and 30. The limit of P a lies on the
  degree-20 prime only, that of P b on both, and that of P c on the degree-30 prime only. The selected and the
  all-126 orders are 2, 4 and 4. The counts of nonzero prime generators at each limit are not predicted, because
  the N+ reduced bases differ from the N- ones.

## Controls (each must fail at the named step)

- **chi_4** (a character, an automorphism): passes T1, fails T2. Since chi_12 = chi_8 chi_4 also sends z_0(N-) to
  z_0(N+) (A5-734) and chi_8 is an involution, chi_4 fixes z_0(N-); it maps the N- limits to N-, not to N+.
- **chi_16** (A5-013's conjugation, anti-linear): fails T2 (A5-734: it sends z_0(N-) to neither +-z_0(N+)).
- **broken** (chi_8 with the sign at z_3 flipped, not a character): fails T1, with at least one basis matrix.
- **identity chart** (arc b read in N+ coordinates without P): leaves V(J_W8(N+)), since s8 = 5 r^3 there is a
  generator of J_W8(N+).
- **moved limit** (the limit of P a with its first coordinate plus 1): leaves V(K(N+)).

chi_9 is not a control. It sends z_0(N-) to -z_0(N+), and the scaling by -1 lies in C^* and fixes every kernel,
so chi_9 composed with that scaling transports as chi_8 does. The record reports it as projective.

Falsifiers of the transfer: a nonzero count in T1, T3 or T7; a limit of a transported W8 arc off V(K(N+)); a
transported arc whose limit lies on another component set than its N- original; a control that passes its step.
