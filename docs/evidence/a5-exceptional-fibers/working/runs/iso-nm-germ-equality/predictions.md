# Predictions for the germ equality (G0) of Iso -> N-

Written before `iso_nm_germ_equality.py` existed. No run of any part of it preceded this file; the expectations
below come from reading the retained files named here. The program reads only retained files and needs no Singular
run.

## Statement under test

Let Y be the closure of the Iso orbit in C^15 and I(Y) its ideal. Let S_W be the weight slice
z(s) = z_0(N-) + sum_k s_k n_k of `build_slice("N-")`. (G0) of [theorem.md](../iso-nm-induced-map/theorem.md) reads:
the ideal of the scheme Y meet S_W at z_0 is J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9).

The proof has three parts.

- **P, the closure ideal.** I(Y) = (mu', eta(u', u'), eta(v', v'), eta(u', v')) in split coordinates
  z' = (u', mu', v'): the four generators of `closure_ideals()["Iso"]` in the strata record. A5-366 (proved)
  carries this: the four generators cut out dimension 11 (a complete intersection), their Jacobian drops rank only
  on the closure of VB, of dimension 7, so the quotient is normal by Serre's criterion, hence a domain since the
  ideal is homogeneous; and its zero set is irreducible of the dimension of the Iso orbit and contains it. This part
  is cited and not recomputed. The README gives the rank argument for the Jacobian locus by hand.
- **R, the restriction.** The pullback of the four generators along z(s) is the ideal J_raw that the retained
  script `../iso-induced-slice-map/map-im-qi.sing` assigns to `J` before any standard basis or component step.
- **E, the equality.** J_raw = J0 as ideals of Q(i)[s1..s9], with polynomial cofactors in both directions, so the
  unit that clears denominators is 1. An equality in the polynomial ring gives the equality in the local ring at the
  origin and in its completion. The Rees construction of the theorem uses this scheme structure, so a radical-level
  agreement is tested as a control that must fail.

## Items

| Item | Check | Prediction |
|---|---|---|
| R1 | the 105 C entries of map-im-qi.sing against C(z_0 + sum s_k n_k) of `build_slice("N-")` | 105 entries, 0 differ |
| R2 | mu', eta(u', u'), eta(v', v'), eta(u', v') at z' = phase^-1 z(s), computed in python-flint from `ETA` of the independent strata verifier and the slice vectors, against the four polynomials of `ideal J=` in map-im-qi.sing, in order | 4 generators, 0 differ |
| R3 | the same four polynomials against the generators of `closure_ideals()["Iso"]` of strata_regularity.py evaluated at z' | 0 of 4 differ |
| E1 | normal form of each J_raw generator modulo J0 (s4, s7, s8 set to 0; s5^2 replaced by -4 s3 s6 - 4 s1 s9; the four leading terms s4, s7, s8, s5^2 are pairwise coprime, so the generators are a Groebner basis) | 0 of 4 nonzero |
| E2 | each generator of J0 as the combination of J_raw that `../iso-lift-column-certificate/unit.txt` exports (records CW), with polynomial cofactors; the exported witness W | 0 of 4 residuals nonzero; W = 1; the exported generator set equals J0 |
| E3 | each generator of J_raw as the exported combination of J0 (records CJ) | 0 of 4 residuals nonzero |
| E4 | rank of the Gram matrix of the quadric s5^2 + 4 s3 s6 + 4 s1 s9 in (s1, s3, s5, s6, s9) | 5, so the quadric is irreducible and J0 is prime of height 4; the germ has dimension 5 = 11 - 6 |
| P1 | rank of the Jacobian of the four closure generators at the Iso representative of the strata record, and at z_0(N-) | 4 at the Iso representative; below 4 at z_0(N-). The value at z_0(N-) is recorded and not predicted |

Recorded and not predicted: whether the C block also equals the left-multiplication matrix `cz_matrix` of the
independent verifier at z(s), as a count of differing entries. The convention of `c_basis` against `cz_matrix` was
not read before this file was written.

## Controls, each predicted to fail the named item

| Control | Change | Fails |
|---|---|---|
| M1 | J0 with s8 replaced by s8^2: the same radical, another scheme | E1: at least one J_raw generator has a nonzero normal form |
| M2 | the W8 germ (s4, s7, s5^2 + 4 s3 s6 + 4 s1 s9 + 4 s2 s8) in place of J0 | E1 |
| M3 | the N+ germ equations of map-ip-qi.sing against the N- ideal J0 | E1 |
| M4 | the pullback without the phase matrix (z in place of z') | R2 |
| M5 | unit.txt with the first CW cofactor negated | E2 |
| M6 | the pullback at the basepoint z_0 moved by one unit along n_8 (s8 -> s8 + 1) | R2 and E1 |

`--self-test` must reject tampered records, each for its named reason, in normal and -O modes.

## Falsifiers of (G0)

A nonzero count in R1, R2, E1, E2 or E3; a witness other than a unit at the origin; a Gram rank below 3 in E4; a
refutation of part P (a second component of V(I) through z_0, or a non-reduced structure of the four generators).

## Cost

Predicted: under 60 s and under 1 GB on the compute workstation. `build_slice` in sympy dominates.
