# Iso -> N-: the germ equality (G0) (ledger A5-744)

(G0) of [the induced-map theorem](../iso-nm-induced-map/theorem.md) reads: the ideal of the scheme Y meet S_W at
z_0(N-) is J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9), where Y is the closure of the Iso orbit and S_W is the N-
weight slice z(s) = z_0 + sum_k s_k n_k. [predictions.md](predictions.md) was committed (9bf01fd33) before
[iso_nm_germ_equality.py](iso_nm_germ_equality.py) existed, and no run preceded it. The program checks every item
exactly over Q(i) from retained files, with no Singular run, and [result.json](result.json) holds every value. Every
prediction held as written.

## The proof, in three parts

### P, the closure ideal (deduction with two exact inputs)

In split coordinates z' = (u', mu', v') let I = (mu', eta(u', u'), eta(v', v'), eta(u', v')), the four generators of
`closure_ideals()["Iso"]` in the [strata record](../../../../a5-strata-regularity/README.md). Then I is prime and
V(I) = Y.

- **Dimension.** On mu' = 0, u' runs over the null cone of eta in C^7 (dimension 6). For u' != 0, v' runs over the
  null vectors of the hyperplane u'^perp, where eta has rank 5 and radical C u'
  (eta is nondegenerate on C^7, so the radical of u'^perp is its perpendicular, C u'): a quadric cone of
  dimension 5. The
  part u' = 0 has dimension 6. So V(I) has dimension 11 = 15 - 4, and I is a complete intersection.
- **Irreducible.** I is built from eta and mu', so SO(7, C), acting on u' and v' together, preserves it. SO(7, C)
  is connected and transitive on the nonzero null vectors of eta: Witt's theorem gives an element of O(7, C), and
  composing it with a reflection in a non-null vector orthogonal to the target gives one of determinant 1. The
  fiber of V(I) over one such vector is the quadric cone above, irreducible because its form has rank 5. The part
  u' != 0 of V(I) is the image of SO(7, C) x fiber under the action map, so it is irreducible, of dimension
  6 + 5 = 11. Irreducible fibers over an irreducible base would not give this without the group. Every component of V(I) has dimension at least
  15 - 4 = 11 (Krull's height theorem), so the part u' = 0, of dimension 6, holds no component.
- **Reduced.** The Jacobian of the four generators has rank 4 at the Iso representative of the strata record (P1
  below), so C[z'] / I is regular at that point. The singular locus is closed and omits a point of the single
  component, so it omits its generic point: the ring is regular in codimension 0 (R_0). A complete intersection
  is Cohen-Macaulay, so it has no embedded component (S_1). R_0 and S_1 give a reduced ring, and a reduced ring
  with one minimal prime is a domain. Hence I is prime.
- **The orbit.** The Iso representative lies on V(I) (checked in P1), V(I) is invariant under the group of A5-366,
  and the Iso orbit has dimension 11 (A5-366, proved). An irreducible closed set of dimension 11 inside the
  irreducible V(I) of dimension 11 equals it, so Y = V(I) and I(Y) = I.

A5-366 (proved) reaches the same conclusion independently, through normality: the Jacobian drops rank only on the
closure of VB, of codimension 4 in V(I), so Serre's criterion makes the cone normal, hence a domain. Either route
carries part P. The route above uses the rank at one point, the transitivity of SO(7, C) on nonzero null vectors
and Krull's height theorem.

### R, the restriction (exact)

The ideal of Y meet S_W in the slice is the pullback of I along z' = phase^-1 z(s). The program builds the four
pullbacks from `ETA` of the independent strata verifier and the slice vectors of `build_slice("N-")`, and compares
them with the four polynomials g_1, ..., g_4 that the retained script
`../iso-induced-slice-map/map-im-qi.sing` assigns to `J` before any standard basis or component step.

### E, the equality (exact)

(g_1, ..., g_4) = J0 as ideals of Q(i)[s1..s9]. With q = s5^2 + 4 s3 s6 + 4 s1 s9:

- s4 = i g_1;
- -16 i s7 = g_2 + g_3 - 2 g_4;
- 8 i s8 = g_2 - g_3 - 8 s2 s7;
- q = -g_4 - 4 s2 s8 + 4 i s7.

Every cofactor is a polynomial, so the unit that clears denominators is 1. An equality of ideals in the polynomial
ring gives the equality in the local ring at the origin, in the analytic local ring and in the completion. The
equality is scheme-theoretic: control M1 shows that an ideal with the same radical fails the same test.

## Results

| Item | Check | Result |
|---|---|---|
| R1 | the 105 C entries of map-im-qi.sing against C(z_0 + sum s_k n_k) of `build_slice("N-")` | 105 entries, 0 differ |
| R2 | the four pullbacks against the four polynomials of `ideal J=`, in order | 0 of 4 differ |
| R3 | the four generators built from the independent `ETA` against `closure_ideals()["Iso"]`, as polynomials in z' | 0 of 4 differ |
| E1 | normal form of each g_k modulo J0 | 0 of 4 nonzero |
| E2 | each generator of J0 as the combination of g_1..g_4 that `unit.txt` of A5-731 exports; the witness | 0 residuals; witness 1; the exported generator set equals J0 |
| E3 | each g_k as the exported combination of J0 | 0 residuals |
| E4 | Gram rank of q in (s1, s3, s5, s6, s9) | 5: q is irreducible, J0 is prime of height 4, the germ has dimension 5 = 11 - 6 |
| P1 | Jacobian rank of the four closure generators | 4 at the Iso representative; 3 at z_0(N-) |

Recorded, not predicted: the C block equals the left-multiplication matrix `cz_matrix` convention of the independent
verifier at z(s) on all 210 off-diagonal entries (0 differ). The rank 3 at z_0(N-) agrees with the germ: J0 has three
linear generators and one quadric.

R3 compares the generators before the substitution, where predictions.md wrote "evaluated at z'". Equal polynomials
in z' are equal after any substitution, so the item is the stronger one.

## Controls

| Control | Change | Result |
|---|---|---|
| M1 | J0 with s8 replaced by s8^2 (same radical, another scheme) | 3 of 4 g_k have a nonzero normal form |
| M2 | the W8 germ (s4, s7, q + 4 s2 s8) in place of J0 | 2 of 4 |
| M3 | the N+ germ equations of map-ip-qi.sing against the N- ideal J0 | 4 of 4 |
| M4 | the pullback without the phase matrix | 4 of 4 differ from the script |
| M5 | unit.txt with its first CW cofactor negated | 1 residual in E2 |
| M6 | the basepoint moved by n_8 | 3 of 4 differ; 3 of 4 nonzero normal forms |

`--self-test` rejects 21 mutated records, in normal and -O modes. Those mutants alter recorded fields and test the
verdict function; the mathematical controls are M1 to M6 inside `--check`.

## What this establishes and what it does not

- **Establishes.** (G0), given A5-366 for the dimension of the Iso orbit. The germ of Y on the weight slice is the
  reduced, irreducible scheme V(J0) of dimension 5.
- **Does not establish.** The universal Pfaffian lemma U and the local product L of the theorem as checked proofs,
  so the identification cell of Iso -> N- stays partial. The same statement at N+ and for W8 has its own record to
  write; M3 shows that the N- ideal does not serve at N+.

## Cost

Measured: 12 s wall and 82 MB on the compute workstation under load (python-flint 0.9.0, sympy 1.14). Predicted:
under 60 s and 1 GB.

## Reproduce

From the repository root:

    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py --check
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py --self-test
