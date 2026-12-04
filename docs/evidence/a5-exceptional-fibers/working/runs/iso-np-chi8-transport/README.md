# Iso -> N+: the chi_8 transport of the identification (ledger A5-749)

D = diag(chi_8) and the slice map P of [A5-742](../w8-np-chi8-transport/README.md) carry the N- weight slice onto the
N+ weight slice. This record shows that they also carry the retained Iso chart, both frames, every Pfaffian generator
and the germ of [map-im-qi.sing](../iso-induced-slice-map/map-im-qi.sing) onto those of
[map-ip-qi.sing](../iso-induced-slice-map/map-ip-qi.sing), each up to an explicit sign. The germ equality
([A5-744](../iso-nm-germ-equality/README.md)) and the induced-map statement
([A5-743](../iso-nm-induced-map/theorem.md)) of Iso -> N- therefore hold at N+ in the retained N+ data, with no new
certificate. [predictions.md](predictions.md) was committed (b2886d31c) before
[iso_np_chi8_transport.py](iso_np_chi8_transport.py) existed; it lists what was read first. The program checks every
item exactly over Q(i) from retained files, with no Singular run, and [result.json](result.json) holds every value.
Every prediction held as written, on the first run. A review of that run then showed that N4 and K4 had been
tested in a weaker form than predicted and that item 3 below rested on an unchecked premise; the program now tests N4
and K4 as predicted and checks the premise (H1), and all three hold.

## Results

| Item | Check | Result |
|---|---|---|
| N1 | C_ip(P s) = D C_im(s) D on the assignments of the two scripts | 0 of 105 entries differ |
| N2 | Q = F_im^-1 D F_ip | diagonal, entries +1 and -1: -1 on frame columns 3, 5, 8, 10, 11, 12, 14, 15 |
| N2 | PF_q(N+)(P s) = w_q PF_q(N-)(s), 126 quadruples, as polynomials | all hold with a sign; each sign equals the product of the four signs of Q (0 differ) |
| N3 | Q_H = FH_im^-1 D FH_ip | diagonal, entries +1 and -1: -1 on frame columns 5, 6, 10 to 15 |
| N3 | H_j(N+)(P s) = u_j H_j(N-)(s), 17 header quadruples | all hold; each sign equals the product from Q_H (0 differ) |
| N3 | selections | the two cells list the same 17 header quadruples and select the same 17 weight quadruples |
| N4 | J0(N+) = (s5, s8, s7, s4^2 + 4 s3 s6 + 4 s1 s9) against J0(N-) under P | 4 of 4 generators correspond up to a unit |
| N4 | the four germ generators of map-ip-qi.sing against those of map-im-qi.sing under P | 4 of 4 correspond up to a unit |
| N4 | the line-226 generators of map-ip-qi.sing as M (s5, s7, s8, q)^T, q = s4^2 + 4 s3 s6 + 4 s1 s9, with polynomial M | 4 of 4 reconstruct; det M is a nonzero constant, so both inclusions hold with polynomial cofactors (1 of 4 generators is a unit multiple) |
| H1 | D on the header slices: D B_k D = chi_8(k) B_k for the 15 basis matrices (rank 15), the two cells move the same nine columns, and chi_8(k) point_k(N-) = point_k(N+) on the six fixed coordinates | 0 basis matrices differ; columns equal; 0 of 6 coordinates differ (without D, 1 of 6 differs) |
| N5 | Lm(N+)[k, j] = w_(sel k) Lm_im[k, j] u_j against the inverse transpose of the retained N+ map | 0 of 289 entries differ (40 nonzero) |
| N5 | the sign vectors (w_(sel k)), (u_j) against `rows`, `header_signs` of [transport.json](../iso-induced-slice-map/transport.json) | equal, with common sign +1 |

On the nine kernel indices, Q is -1 on {2, 4, 5, 6, 8, 9} and Q_H is -1 on {4, ..., 9}. So
w_q = (-1)^|q meet {1, 3, 7}| and u_j = (-1)^|q_j meet {1, 2, 3}|, which is the sign law that A5-732 read off the
retained maps. That record held the frame congruence as a hypothesis; for Iso it is N2 and N3 here.

## What follows

1. **Germ at N+.** D carries the Iso closure ideal onto itself (T3 of A5-742) and the N- slice onto the N+ slice by
   P. The ideal of the Iso closure on the N- slice is J0(N-) (A5-744). Its image under the inverse of P^* is the
   ideal of the Iso closure on the N+ slice, and by N4 that image is J0(N+) = (s5, s7, s8, s4^2 + 4 s3 s6 + 4 s1 s9).
   The four generators of map-ip-qi.sing generate the same ideal, since they are the P-images of the N- script
   generators, which generate J0(N-) by part E of A5-744.
2. **Lift identities at N+.** P^* is a ring isomorphism that maps the maximal ideal to itself, J0(N+) onto J0(N-)
   and, by N1, the 10-Pfaffian ideal of C_ip onto that of C_im. Applied to the 17 certified identities of A5-731,
   H_j(N-) - sum_k Lm_im[k, j] PF_(sel k)(N-) in J0(N-) + m I, it gives the same membership at N+ for
   H_j(N+) - sum_k Lm(N+)[k, j] PF_(sel k)(N+), with Lm(N+) the matrix of N5 and the cofactors transported. The
   same holds for the spanning and independence identities of A5-731 and A5-733.
3. **The induced map at N+.** The header slice of a cell moves nine coordinates of C(z) = sum_k z_k B_k from its
   boundary point. By H1 the D-image of the N- header slice is the N+ header slice, and by N3 the N+ header frame is
   D times the N- header frame up to the signs Q_H. Each part of the N- theorem (U, L, I, B, G) transports by
   the linear isomorphism (D, P), which commutes with the G_2 derivations and the scaling and negates the boost
   (A5-742). So the statement of A5-743 holds at N+ with Lm(N+) exactly when it holds at N-; its status at N+ is the
   status of A5-743, and parts U and L are as open there as at N-.

Item 1 and item 2 are deductions from exact identities and proved rows. Item 3 is a deduction from A5-743, which
stands as `survives`.

## Controls

| Control | Fails at | Result |
|---|---|---|
| K1, P replaced by the identity | N1 | 105 of 105 entries differ |
| K2, chi_4 in place of chi_8 | N1 | 56 differ |
| K3, sigma without the transposition (7 8) | N1 | 14 differ |
| K4, column 7 of F_ip negated in the script data, everything recomputed | N5 | Q stays diagonal with that one sign changed; 56 Pfaffian signs change and still equal the frame products; 30 lift entries differ |
| K5, one entry of the row signs negated | N5 | the 4 nonzero entries of that row differ |
| K6, J0(N-) used at N+ | N4 | 2 of 4 generators correspond under P (s7, s8); 0 of 4 script generators reconstruct over (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) |

## Scope

- One basepoint, z_0(N+); A5-415 carries the statement along the N+ orbit.
- The slice map P is read from the A5-742 record and must be monomial with rational entries; this record does not
  recompute it. N1 fails if it is wrong.
- N5 is not a second certificate of the sign law: A5-732 proved that law on the two retained maps. What N2, N3 and N5
  add is its source, the two frame changes, and so the reason the retained N+ map is the transport of the N- one.
- H1 was added after the first run and has no committed prediction; it is a check, not a test of a forecast.
- The identification cell of Iso -> N+ stays partial for the reason the N- cell does: parts U and L of A5-743 are
  not machine-checked. The real-arc cell of Iso -> N+ is untouched.
- The frames are compared at the constants the scripts assign. The program refuses a frame change that is not a
  sign diagonal, and then the transport would need the compound matrix of Q.

## Reproduce

From the repository root, with python-flint and sympy:

```sh
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py --check
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py --self-test
```

The run takes 2.8 s and 98 MB on the compute workstation (measured, one run). `--self-test` requires each of the
fourteen verdicts to reject its mutated record, 34 mutants in all.
