# Gram counts and a section of W8 before replay

The [three affine counts](README.md#points-over-finite-fields) are prior results.
A separate weighted calculation already reports agreement at every odd prime through
41 and at 9, 25 and 49. Those are retrospective targets. In the original
[z coordinates](../a5-zero-divisor-strata/README.md), predict the same formulas
at 43 and 47. Reversing the character must miss G at every field. Replacing
UV − W² by UV must change at least one G total. At 3, 5, 7 and 9 expect
coordinate convolution to agree cell by cell with the Gram weights.

For every field above expect W8 to have q^12 affine points, q^11 − q^5
per nonzero common norm. On the section supported on coordinates 1,2,3
of each seven-vector, enumerate all W8 pairs at 3, 5, 7 and 9 and take
the rank of the full 15 by 15 block C_z. Predict q^4 points with
D = q² + q(q² − 1) dependent pairs including zero. Predict rank zero
at the origin, 6 at (1 + χ(−1))(q² − 1) pairs, 8 on the rest of D,
10 off D and no other ranks. Any mismatch rejects the corresponding
prediction. This section tests a possible residual beyond elementary counts.

Run locally with Node 24, default flags and environment, deterministic
integer tables and BigInt totals. No solver, external resources or custom
memory or time limit. Bound by q ≤ 49, at most q^4 scalar tests per field
plus convolution and matrix checks only through 9. Use independent workers
for fields on the nine logical CPUs, two at a time. Standard output holds
one row per field. A missing row or interrupted process is inconclusive.
No previous timing, intermediate checkpoints or long run planned.
