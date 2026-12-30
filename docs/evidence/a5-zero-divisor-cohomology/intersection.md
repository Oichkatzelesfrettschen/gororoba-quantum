# Gluing the two W8 exceptional components

Use the [retained A5-456 frames](../a5-kernel-attachments/w8_component_models.py)
and the [projective image models](w8.md). All intersections and unions
here are reduced. Over Q(i) the input identifying the components at
the two basepoints is A5-456 with A5-475. Over a finite field of
characteristic >3 containing i, the result concerns those same explicitly
embedded image models. Equality with a separately reduced Rees fiber
would additionally require compatibility with specialization. There
is no assertion of descent across the nonsplit primes.

## Common coordinates

Work first at N− with one-based coordinates y. The two sets of linear
forms together give

    y1=y2=y3=y5=y7=y9=y23=y24=0,  y8=−y17,
    (y11,y12,y14,y21)=i(y16,y13,y15,y22).

This leaves 11 free coordinates. For MAP30 the six symmetric entries
11,12,14,22,24,44 and the wedge entries 13,14,23,24,12 become

    (y4,y17,y6,y20,−y19,−2i y18),
    (y10,2y16,i y15,−2y22,−i y13).

They are independent. In particular w14 comes from −2i y11.
The nine cubic entries vanish. Extend S30 by a zero third row and
column, and set w34=−w12. For D=diag(1,−2i,−2i,1), substitution gives

    S20 = D S30 D,     2w20 = (∧²D) w30.

Conversely the nine cubic entries of MAP30 are an invertible recombination
of LINEAR20 (permutation and nonzero factors). The four S20 entries
13,23,33,34 are respectively y5, 2i y9, −2i y7, −i(y8+y17).
Thus either restriction cuts out exactly the common span inside its
own linear space. Conjugation gives N+.

The two symplectic pairs have the same multiplier −2i under D.
Consequently a wedge a∧c with c perpendicular to a goes to the allowed
wedge Da∧(Dc/2), compatibly with the symmetric direction. The inverse
works as well. Pure wedges give the same B because every Lagrangian
plane meets H={a3=0}. Where S20 is nonzero its restricted Veronese
direction lies in P(H). This proves that the intersection I is precisely
the N=0 boundary of C30, also the union in C20 of B with the rank-two
bundle restricted to P(H). No scheme-theoretic multiplicity is computed.

## Counts and cohomology

Writing P_d=1+q+…+q^d and U=C20 ∪ C30, we get

    #I = P_3 + q²P_2,
    #U = P_3 + q²P_3 + q³(P_2+q).

Use the same geometric rational ℓ-adic conventions and compact-support
sequence as in [the component proof](w8.md). For C20 and I the open
bundle and closed B have no odd cohomology with compact supports. In
degree 2j the localization sequences therefore give short exact rows

    0 → H^(2j−4)(P^m)(−2) → H^(2j)(X) → H^(2j)(B) → 0

for (X,m)=(C20,3),(I,2), with negative degrees zero. Restriction is
the identity on the common B. On the left, proper pullback along the
closed inclusion of total spaces corresponds to ordinary restriction
on the bases by naturality of the vector-bundle Thom isomorphism
(the compact-support pushforward along the bundle has only degree
four, canonically the constant twist by −2, compatible with base
change). Hyperplane powers restrict surjectively. Lifting first on B
and correcting the difference on the left proves surjectivity in the
middle. Thus the difference of the two restrictions onto I is onto.
The closed-cover sequence from the exact sequence of constant sheaves
on U, its two components and I gives H^(2j+1)(U)=0.

Independently, the complement of C20 in U is exactly N≠0 in C30,
the rank-three bundle over the blowup D of P² at O in the component
proof (here D denotes the surface). Localization directly gives
an extension of H^(2j)(C20) by H^(2j−6)(D)(−3) in degree 2j and
zero odd groups. Thus the even groups have Tate graded pieces, with
multiplicities 1,1,2,3,3,2 in degrees 0 through 10 by steps of two.
This uses the geometric filtration. It gives neither a splitting of
motives nor an odd class on U from the deliberately selected cuts.

## Controls and remaining scope

[Prediction](intersection-predictions.md) precedes [the program](intersection.mjs).
Run `node intersection.mjs | diff -u intersection.txt -` with pipe failure
detection here. The program reads the retained tables, checks Gaussian
integer identities on the 11 free basis vectors and separately inverts
both frames modulo each prime. It enumerates all lines in H and all
perpendicular vectors, normalizing the 24-coordinate images including
the pure wedges. The [rows](intersection.txt) show equality at both
roots at 5 and 13. Reversing the MAP30 w14 sign preserves both counts
but loses 580 and 28236 left points respectively. The union column
uses inclusion–exclusion with the earlier component formulas. Initial
Node 24.24.0 elapsed time was 2.29 seconds.

Iso is a different degree-23 component (A5-446). A separate test would
partition its 68 retained quadrics in P¹⁶ by first nonzero coordinate
and certify each proposed elimination by substitution and inverse
on its chart. One uncovered denominator-zero case or a discrepancy
between the chart sum and an independent finite-field count would
invalidate that stratification. No Iso count is inferred here.
