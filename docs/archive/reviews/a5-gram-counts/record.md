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
| Gram-2 | computed | All 17 fields reject the reversed sign and omitted W² | gram.txt lines 2–18 and gram.mjs | Either mutant preserves a G total |
| Gram-3 | inference, hand proof | The W8 quaternion section has only the four predicted block ranks with the stated counts | gram.md, W8 section and gram.txt lines 2–5 | A rank cell off prediction |
| Plane-1 | inference, hand proof | The normalized plane quartic has Jacobian 160.a1 over the rationals | plane.md, Identification and its two linked sources | A different rational twist after substitution |
| Plane-2 | computed | All 18 smooth counts match E | plane.txt lines 2–19 | A direct count mismatch |
| Plane-3 | inference, hand proof | The reduced component persists on padding at every level | plane.md, Persistence | A failed cofactor restriction |
| Plane-4 | refuted by computation | All eligible points remain zeros after changing coordinate 16 to one | plane.txt lines for 13, 29, 43 and 47 | One full block of rank 30 |

## Review state

Author checks cover exact replays and the chart and rank arguments above.
The first two prediction commits are ed2e085 and 32f6940 for their
respective experiments. Earlier counts are retrospective. The local
review tools are absent. No independent reader, Advisor, hosted review
or owner verdict is recorded. The draft remains open for those passes.
