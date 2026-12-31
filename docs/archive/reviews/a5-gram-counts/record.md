# A5 arithmetic review brief and proposed findings

Draft for independent review. Verify the determinant signs at null u, the
W8 block ranks, the two missing branches in the plane chart, the rational
Jacobian changes and the scope of the padding identity. Compare predicted
and measured counts, check integer bounds and try the two stated mutants.

## Proposed findings for the A5 ledger owner

All entries dated 2026-12-30. The arithmetic reviewer checks each source
and assigns permanent IDs after reconciliation. Evidence paths below are
relative to [the record](../../../evidence/a5-zero-divisor-cohomology/README.md).

| ID | Class and status | Claim | Evidence | Falsifier |
| --- | --- | --- | --- | --- |
| Gram-1 | inference, hand proof | The three counts of A5-801 hold over every odd finite field in the original z model | gram.md, Proof and Projective counts | One discrepant odd field |
| Gram-2 | computed | All 17 fields reject the omitted W² | gram.txt lines 2–18 and gram.mjs | The omitted-W² mutant preserves a G total |
| Gram-3 | inference, hand proof | The W8 quaternion section has only the four predicted block ranks with the stated counts | gram.md, W8 section and gram.txt lines 2–5 | A rank cell off prediction |
| Plane-1 | inference, hand proof | The normalized plane quartic has Jacobian 160.a1 over the rationals | plane.md, Identification and its three linked sources | A different rational twist after substitution |
| Plane-2 | computed | All 18 smooth counts match E | plane.txt lines 2–19 | A direct count mismatch |
| Plane-3 | inference, hand proof | In characteristic zero the reduced component persists on padding at every level | plane.md, Persistence | A failed cofactor restriction |
| Plane-4 | refuted by computation | All eligible points remain zeros after changing coordinate 16 to one | plane.txt lines for 13, 29, 43 and 47 | One full block of rank 30 |
| Plane-5 | inference, hand proof from A5-358 | f_6(x,s,0) = ±(Q+s²)³ ((Q+s²)²−4Δ)² | plane.md, The A_6 cofactor | A point where the block determinant differs from the squared formula times s² |

## Review state

Author checks cover exact replays and the chart and rank arguments above.
The first two prediction commits are ed2e085 and 32f6940 for their
respective experiments. Earlier counts are retrospective. The
independent passes stand at the end of this file.

## Replay environments

The original replays ran under Node 24.24.0 and a second set under Node
22.24.0. A sparse checkout needs docs/evidence/a5-kernel-attachments and
docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map,
which intersection.mjs and iso.mjs read.

## W8 exceptional component addendum

Prediction f104a42 precedes these replays. The same reviewer and date
apply. Independent readers should check the graph over the cubic base
point, boundary contraction and the connecting map before admission.

| ID | Class and status | Claim | Evidence | Falsifier |
| --- | --- | --- | --- | --- |
| W8-1 | inference, hand proof | The two uncut reduced models have zero odd cohomology for p>3 | w8.md, uncut models and cohomology | A missing stratum or odd group |
| W8-2 | inference, hand proof | The chosen cuts carry genus-one H¹ twisted into degrees five and seven | w8.md, sections and cohomology | A nonzero connecting map or incorrect strict transform |
| W8-3 | computed | Twelve fields agree on the curve trace and all seven extension recurrences hold | w8.txt lines 2–13 and w8.mjs | A direct count mismatch |
| W8-4 | computed | At 5 and 7 projective image sets give both full and both cut totals | w8.mjs, images and w8.txt lines 2 and 5 | A different normalized image cardinality |

## W8 intersection addendum

Prediction 86fef9d precedes the embedded tests. The same ledger owner
should check the common span, Thom restriction and independent open
complement. This review is pending. Scope is the retained image models.

| ID | Class and status | Claim | Evidence | Falsifier |
| --- | --- | --- | --- | --- |
| W8-5 | inference, hand proof | The reduced intersection is the cubic-zero boundary | intersection.md, Common coordinates | A boundary point outside the other component, or an intersection point with N≠0 |
| W8-6 | computed | The embedded sets coincide at both roots over 5 and 13 and the sign mutant moves points | intersection.txt lines 2–5 and intersection.mjs | An unmatched point or an unchanged mutant set |
| W8-7 | inference, hand proof | Restriction from C20 is onto in even degrees and the union has zero odd cohomology | intersection.md, Counts and cohomology | A nonzero restriction cokernel or odd group |

## Iso addendum

Prediction 2a2eaf9 precedes the elimination. The candidate polynomial
and two small counts are prior work. The ledger owner should verify
the input digests, all square steps and the empty last branch. Independent
review remains pending.

| ID | Class and status | Claim | Evidence | Falsifier |
| --- | --- | --- | --- | --- |
| Iso-1 | inference with exact substitutions | The reduced 68-quadric model over fields containing i of characteristic other than two admits eight affine cells | iso.md and iso.txt lines 1–9 | A residual polynomial, invalid pivot or uncovered point |
| Iso-2 | computed | Direct substitution succeeds over 5, 9, 13 and 25 and independent enumeration agrees at 5 and 9 | iso.mjs and iso.txt lines 10–14 | A missed or duplicate projective solution |
| Iso-3 | inference, hand proof | Ordinary odd cohomology vanishes and the even Tate multiplicities are 1,1,2,3,1 | iso.md, Consequences | A failed closed filtration or different Betti number |

## First pass

| # | Finding | Disposition |
|---|---|---|
| 1 | missing tangent control; the plus-sign check cannot fail | Fixed in 80b3993b1: the cut loses p^3 at 5 and 7, and the plus sign is stated as arithmetic |
| 2 | reversed sign is no mutant; omitted W^2 asserted in one field alone | Fixed in 09dd1cc38 |
| 3 | bridge to characteristic three | Fixed in d707a91b1 and e1fb3fbde. Refuted: the report's X = 4(x+1); X = 4(x-1) gives the curve |
| 4 | omitted steps; frame determinants | Fixed in 159c240a6 |
| 5 | record wording, Iso mutant | Fixed in 721468fa7. Boundary: ideal membership and separability at 2 and 5 have no replay |
| 6 | hypothesis on the A_6 cofactor beside A_5 | Proved in 29b90a553 by a 2 by 2 block reduction; attack this proof first |
| 7 | the W8 models in characteristic three | Boundary: the claim is not widened |

## Second pass

Iceman, Iceman contributor and Mistral 5 Flash answered "proceed" on e1fb3fbde. Each reproduced the five replays, and one
checked the block determinant at 528 cases modulo 101.

| # | Finding | Disposition |
|---|---|---|
| 1 | row Plane-3 omits "characteristic zero" | Fixed |
| 2 | x names two objects in plane.md; "odd order" is ambiguous | Fixed |
| 3 | the Frobenius eigenvalue of each class is implicit | Fixed: gram.md gives the table and why the Betti totals and weights force it |
| 4 | the Pfaffian identification is cited, not recomputed | Fixed: plane.md holds a block that compares both sides at 60 random points |
| 5 | the good reduction at 3 is a hand argument | Boundary: the counts at 3 and 9 agree, and the page names its sources |
| 6 | the rank criterion extends to every s other than zero | Boundary: a corollary of the proved identity |

## Last local seat

The Advisor timed out three times on 2026-12-30 and then refused the session, so the fallback list filled the seat. Its earlier routes gave no
report: a spent pool, a free limit, a reader that ruled on no row and a time limit. DeepSeek v4.1 Flash at high effort read f9d0d5bba and answered "fix first". It let 11 of the 13 dispositions stand.

| # | Finding | Disposition |
|---|---|---|
| 1 | "nothing cancels" is false: L_7 cancels in the union, and M_6 where ε = 1 | Fixed: the argument takes out the powers of the hyperplane class and compares the remaining eigenvalues as multisets. The table stands |
| 2 | the discriminant of the quartic is 2^14·5 | Fixed |
| 3 | the counts of points behind a boundary row have no retained check | Fixed: a block in plane.md |
| 4 | the falsifier compares a determinant with a formula for its root | Fixed |
| 5 | the mutant assertion passes at a zero count | Fixed: it requires a positive count that differs |
| 7 | hosted round: the seed of the 60-point check names no draw | Fixed: index 510 of a retained draw, with its reserved row |
| 6 | hypothesis: the Jacobian of the curve C of the W8 section is isogenous to the double cover | Boundary: w8.md asserts no isomorphism, and the determinant pencil gives the test |
