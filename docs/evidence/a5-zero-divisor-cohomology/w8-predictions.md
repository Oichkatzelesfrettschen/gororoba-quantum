# W8 exceptional models before replay

Use the rational models of A5-456, with P_d=1+q+…+q^d.
Predict uncut projective totals

    C20 = P_3 + q² P_3
    C30 = P_3 + q² P_2 + q³(P_2 + q).

Cut C20 by Σ s_jj = Σ λ_j s_jj = 0 for λ=(0,1,2,4).
Cut C30 on the cubic coordinates by homogenizing
y²=(−x)(−1−2x)(−3−4x) in (x,y,z)=(a1,a2,a4).
This cubic is deliberately matched to the first pencil by t=1/(x+1).
Predict replacement of the last P_3 and the last (P_2+q) respectively
by the same q+1−A_r, with A_0=2, A_1 from the prime count and
A_r=A_1 A_(r−1)−p A_(r−2) at q=p^r. Expect some nonzero A_1.
Missing the tangent over [0,0,1] should lose q³ on the second cut.
A plus sign in the recurrence should fail at every square.

Test p=5,7,11,13,17 through r=2 and 5,7 through r=3. Compare direct
quadric and cubic counts against the pencil character sum. Enumerate
the projective image strata independently at 5 and 7 including the
boundary. Any mismatch rejects the relevant prediction. These are
selected cuts, with no claim of ambient persistence.

Use Node 24 locally with default flags, two field workers at once,
deterministic integer counts and no solver, external resource or custom
caps. At most 343² affine pairs per field plus bounded image sets at
5 and 7. No prior timing. Keep standard output, no checkpoints. A
missing row or resource failure is inconclusive.
