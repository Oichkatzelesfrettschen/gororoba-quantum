# W8 -> N+: two-sided real limits by the chi_8 transport of W8 -> N- (ledger A5-742)

This record carries the real-limit statement of [A5-741](../w8-nm-real-limits/README.md) (W8 -> N-) to the N+
basepoint. The map is the grading character D = chi_8 of [A5-734](../../../structure/README.md). A5-734 checks D at
the basepoint alone. Here D is checked on every object the A5-741 argument uses: the kernel map C(z) at every z, the
global closure ideals, the retained weight-slice charts and their germs, and the arcs.
[predictions.md](predictions.md) states each item before the producer existed. No exploratory run preceded it, and
every prediction T1 to T9 held. T10 was added after review (see "Added after review").

## Setting

D = diag(chi_8(k)), k = 1..15, with chi_8(k) = (-1)^popcount(k & 8): +1 on z_1..z_7 and -1 on z_8..z_15. On the
physical coordinates z_k = y_k + i y_(16+k), D changes the sign of y_k and y_(16+k) together, because
popcount((16 + k) & 8) = popcount(k & 8). So D is a real orthogonal involution of A_5, and it is an algebra automorphism
(A5-734, G1).

## What the producer checks

[w8_np_chi8_transport.py](w8_np_chi8_transport.py) runs in SymPy and Singular 4.4.1 over Q and Q(i).
[result.json](result.json) holds every computed value. The tool version, the time (34 s) and the memory (87 MB) were
measured on the compute workstation and are not fields of result.json.

| Item | Check | Result |
|---|---|---|
| T1 | D C_k D = chi_8(k) C_k for the 15 basis matrices of `_c_basis()`, so C(D z) = D C(z) D for every z | 0 of 15 fail |
| T2 | D z_0(N-) = z_0(N+) | exact |
| T3 | D on the closure ideals of the [strata record](../../../../a5-strata-regularity/README.md) (split coordinates), by reduction modulo a standard basis over Q | W8 -> W8, Iso -> Iso, N- <-> N+, X+ <-> X-: 0 nonzero normal forms |
| T5 | D n_k(N-) in the span of the N+ normal vectors | all nine; s -> P s with P = -sigma, sigma = (4 5)(7 8) |
| T6 | C_wp(P s) = D C_wm(s) D on the 105 assignments of the retained W8 scripts; map-wp-qi.sing against build_slice("N+") | 0 differ; 0 differ |
| T7 | P^*(J(N+)) = J(N-) for the W8 germs and the Iso germs (line 226 of the retained W8 and Iso map scripts), both inclusions | 0 nonzero normal forms in all four directions; the N+ W8 germ without P is not in the N- germ (3) |
| T8 | arcs a, b, c of A5-741 mapped by P, in the N+ chart | J_W8(N+) = 0, Iso generators nonzero, rank 6 at r = 0 and 10 at r = 3/7 |
| T9 | limits of the 24 selected Pfaffians of W(N+) on the 144 relations of K(N+) and on the minimal primes of K(N+) | P a: C_20 only; P b: C_20 n C_30; P c: C_30 only; orders 2, 4, 4 |
| T10 | orbit tangent of G_2 and the scaling at z_0(N+) (14 derivations and the identity), and its joint rank with the nine normal vectors of build_slice("N+") | tangent rank 6, joint rank 15; control (a tangent vector for one normal vector): joint rank 14 |

The basepoint-membership check of the producer (point_Nm, point_Np: the boundary points of N- and N+ against their closure
ideals) does not pass through D and reads 0 for every map, the controls included. It binds the retained basepoints to
their closures and is not a check of D.

The statement that the arcs stay in the W8 germ with rank 10 for small r != 0 is a deduction from T1, T6 and the
all-parameter minor argument of A5-741. The producer computes the rank at r = 0 and r = 3/7 only.

T1 replaces the 3,003-minor sweep of A5-741 at N+. Every rank and kernel statement at N+ is the image of one at N-.

## The transport

1. **The W8 orbit is D-invariant.** By A5-366, the nullity-8 orbits inside the W8 closure are W8 and Iso. D preserves
   the W8 closure ideal and the Iso closure ideal (T3) and the rank of C (T1). The orbits of the Iso closure are Iso,
   B9, VB, N+ and N- (the closure order of the strata record), and Iso alone has rank 10 among them, so D maps Iso
   onto itself. A point p of W8 with D p in Iso would give p = D (D p) in Iso, and the orbits are disjoint. So D maps
   the W8 orbit onto itself.
2. **Kernels and bordered kernels.** For an automorphism chi, L_(chi a) = chi L_a chi^-1, and T1 gives
   ker C_(D z) = D ker C_z. D is orthogonal, so D (P meet z^perp) = D P meet (D z)^perp.
3. **Both directions.** The map (z, P) -> (D z, D P) is a homeomorphism of C^15 x Gr(5, C^15). It carries the kernel
   graph over W8 onto itself and z_0(N-) to z_0(N+), so the closed-graph fibers satisfy
   Gamma_0(N+) = D Gamma_0(N-). A real arc gamma in W8 ending at z_0(N+) has a real image D gamma in W8 ending at
   z_0(N-), and D is an involution. So the bordered-kernel limits along real arcs at N+ are exactly the images
   under D of those at N-, which is {P meet z_0(N+)^perp : P in Gamma_0(N+)}. The exclusion and the realization of
   A5-741 both transport, and so do the points where the components meet.
4. **Characteristic 0 at N+.** The four steps of A5-741 hold at N+ with the N+ rows. The Schur-form kernel map needs
   B(z_0(N+)) invertible, which holds because rank C(z_0(N+)) = rank C(z_0(N-)) = 6 (T1). The Pluecker identity is
   general. Density needs J_W8(N+) prime and the Iso germ proper in it; both are images of the N- germs under the
   linear map P (T7). The blowup fiber uses A5-474 and A5-475 at N+, and A5-447 gives the two primes of degrees 20
   and 30 at N+. So Gamma_0(N+) = Proj F(I) = V_+(K(N+)) = C_20 u C_30.
5. **Components.** Every limit plane lies in ker C(z_0), and D maps ker C(z_0(N-)) onto ker C(z_0(N+)) linearly. So
   D induces a linear isomorphism between the Pluecker charts at the two basepoints, and it preserves the degree of
   every subvariety. It carries C_20, C_30 and C_20 n C_30 of N- onto the components of the same degrees at N+.
   Arcs a, b and c illustrate this: their images reach C_20 only, C_20 n C_30 and C_30 only at N+, as their
   originals did at N-.
6. **The statement at N+ is intrinsic.** A5-741 quantifies over every real arc in the W8 orbit at z_0(N-), on or off the
   slice. D is a real linear bijection of C^15 with C(Dz) = D C(z) D (T1), so ker C(Dz) = D ker C(z). D maps the W8
   orbit onto itself (T4), real points to real points and z_0(N-) to z_0(N+) (T2), and is orthogonal, so it maps
   z_0(N-)^perp to z_0(N+)^perp. Hence the limit set at N+ is the D-image of the limit set at N-. The transversality of
   the N+ slice (T10) is used only to express Gamma_0(N+) on the N+ weight slice.

## Controls

| Control | Step it must fail | Result |
|---|---|---|
| chi_4 (a character) | T2 | passes T1; fixes z_0(N-); the image of the N- closure ideal leaves the N+ closure ideal (7 nonzero normal forms, both directions), and X+ <-> X- fails (1) |
| chi_16 (A5-013's conjugation, anti-linear on z) | T2 | sends z_0(N-) to neither +-z_0(N+) |
| chi_8 with the sign of z_3 flipped (not a character) | T1, T3 | 15 of 15 basis matrices fail; every closure pair fails (1 nonzero normal form for W8, Iso and N+-, 37 for X+-) |
| arc b read in N+ coordinates without P | T8 | two W8 generators nonzero; rank 14 at r = 3/7 |
| limit of P a with its first coordinate plus 1 | T9 | 19 relations of K(N+) nonzero |
| one normal vector of build_slice("N+") replaced by a tangent vector | T10 | joint rank below 15 |

chi_9 sends z_0(N-) to -z_0(N+) and passes every closure check. The scaling by -1 lies in C^* and fixes every
kernel, so chi_9 is a projective transport, not a failed control.
`--self-test` rejects twenty-four mutated records, in normal and -O modes. The mutants alter recorded fields and test the
verdict function; the mathematical controls run inside `--check`.

## Added after review

T10 and its expectation were written after the local review of this record and before its first run. The first run read
tangent rank 6, joint rank 15 and control joint rank 14. The expectation was
tangent rank 6 and joint rank 15, as at N- in A5-741, and the control (one normal vector replaced by a tangent vector)
must give a joint rank below 15. [predictions.md](predictions.md) is frozen and does not list T10.

## Scope

- One basepoint, z_0(N+). A5-415 carries the statement along the N+ orbit.
- The identification cell of W8 -> N+ stays partial. This record identifies the weight-slice presentation with the
  geometric fiber at N+. The header-slice lift of A5-724 still has no certificate package of the A5-731 kind.
- Iso -> N+ waits on the real-limit argument for Iso -> N-. T1, T2, the Iso closure in T3 and the Iso germs in T7 are already
  checked here, so the transfer then needs only its own arcs.
- The producer reads the retained N- and N+ W8 and Iso map scripts, bound by sha256 in result.json. It does not
  regenerate them.

## Reproduce

From the repository root, with Singular 4.4 on PATH and python-flint, sympy and the repository's `parallel` module:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py --self-test
