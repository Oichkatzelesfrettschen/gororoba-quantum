# Review record: ledger corrections of the hardware reinterpretation audit (QPU-136)

The owner chose no local reviewer and `agy` on gemini-4-neon-high as red-teamer on 2026-11-30. It ran read-only from the branch worktree at 424431684, with every agy MCP server disabled; `git status` read clean after the run. The Advisor reviewed last.

## Findings and dispositions

1. A5-206 put the Garnet operand e_1 + i e_3 into R_16 = N+ u N- on its complex nullity alone (agy). Upheld: A5-357 and A5-359 define the strata in the doubling coordinates z_k = y_k + i y_(16+k), and the operand's scalar i lies outside them. Fixed: the scope sentence states that the Garnet operands are unclassified, and the audit's item 6 drops the inference.
2. A5-180 and A5-184 called the B_t sign-network sharing a hypothesis and quoted the audit's grid as t = 1/2, 2 and 3 for both patterns (agy). Upheld: D_t multiplies the real coordinate by t, so for t > 0 the congruence of A5-693 scales each entry of L_x at a pure operand, and of K for a pair of units, by a positive factor. Fixed: both rows state the corollary, mark it unretained, and say the run does not separate A_5 from any B_t with t > 0. The audit's sign-network section records the same correction. The retained check stays open as its own work item.
3. A5-372 cited A5-693 for every B_t, but A5-693 holds for t != 0, and B_t acts as t L_a on the probed pure columns (agy). Upheld. Fixed: the row reads "t != 0" and names the scale.
4. A5-207's "unchecked in B_t" contradicted A5-684 (agy). Upheld: membership in V(Q) and V(G) is a property of the operand, and A5-684 keeps every real kernel for t != 0; the audit's "G" was the fiber tangent cone of the scalar-mutation record. Fixed: the A5-207 edit is withdrawn, and the audit's item 7 and verdict row are corrected.
5. A5-211 kept an unscoped "no measured operand" beside the scoped A5-206 and A5-212 (agy). Upheld. Fixed: the row takes the same scope.
6. 5.64 rests on the unrounded prediction 3.948193, while the row printed 3.95 (agy). Fixed: the row prints 3.948. The change from 5.2 to 5.26 corrects a truncation of 5.2559 from `analysis.json`, and agy confirmed both figures and the shared s808 null.
7. Boundary: A5-192's "within 0.15 of the integer nullity" also covers the cocycle-free reading, whose ideal is not a nullity, and the twins are separate compiles (A5-242). Neither is an audit item, so both stay as written.
8. The review-record additions match the hosted threads and fix commits of the inventory and offsheet-mechanism pull requests (agy, confirmed).
9. agy also reported that the audit's L_x pattern does not flip globally at t = -3, since the index-0 row and column keep their signs. Boundary: this is an audit statement outside these ledger rows, recorded here for the retained sign-network check.

## Validation

`docs/evidence/a5-exceptional-fibers/ledger.py --check` exits 0. `scripts/check_markdown_links.py` runs on the compute workstation at the fixed head.
