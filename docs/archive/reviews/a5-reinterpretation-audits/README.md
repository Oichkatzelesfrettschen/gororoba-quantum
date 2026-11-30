# Review record: reinterpretation audits of the hardware rows (FC-038, FC-039)

The owner chose `codex` on gpt-daybreak-blue-latest at high effort on 2026-11-30. It ran read-only at 756de4890. It could not reach the compute workstation from its sandbox (socket not permitted), so it checked the notes against the ledger and the retained artifacts only. The Advisor reviewed last.

## Findings and dispositions

1. The row count read 49, but the table holds 48 unique rows (A5-669 appeared twice), and the inclusion rule did not match the exclusions (codex). Fixed: the row set is recomputed mechanically on the compute workstation and stated in three groups. 38 rows name the hardware (40 matches, less A5-327 and the bearing row A5-720), 3 rows analyze the IBM runs without naming them, and 7 analytic rows concern the measured operands. A5-238 is estimator algebra and stays out.
2. "No row is refuted" seemed to conflict with the Garnet case firing A5-206's falsifier (codex). Refuted on reading the whole row: the falsifier needs a case outside the enumerated programs that measures an operand in Iso, X+, X-, V^a+- or N+. Whether a Garnet operand lies there is undecided, so A5-206 stays unresolved, and the note says what decides it.
3. A5-182's largest deviation is 0.1504 against 0.15 (codex). The row itself states "0.15 at two decimals", so the agreement holds under the row's own rounding, and the note now says so.
4. A5-185 has a candidate mechanism, A5-186, that two independent compiles reproduce in size and sign, while the 6-CZ rule read `unresolved_batch` (codex). Advisor: A5-185, A5-194, A5-197 and A5-231 are already refuted in the ledger, and A5-240 records the leak as its finding. Fixed: those rows move from "contradictions" to "recorded deviations", each with its candidate cause and its cheapest check.
5. The claim that B_t shares the sign network rested on an unretained computation (codex). Fixed: the note marks it a hypothesis computed at t = 1/2, 2 and 3. It says A5-648 and A5-693 prove the cocycle relation and the congruence, not the compiled network.
6. The irrational T value (3 + sqrt 5)/8 cannot be a Fraction (codex). Fixed: the method sentence covers the rational values only, and the T value is named as the floating-point closed form of the Ascella scripts.
7. A5-234 sat under agreement without a tolerance (codex). Fixed: it moves to a descriptive section with A5-372.
8. Wording correction 1 did not quote A5-180 exactly (codex). Fixed: each row is quoted separately.
9. The decline of the A5-632 edit was confirmed (codex).

10. Advisor, last: the unresolved list named row ranges that included rows judged elsewhere; the verdict rules lacked the two new categories; the coverage sentence claimed rows that carry no measured value; and the two hand-picked groups of the row set may be incomplete. Each is fixed in the notes.

## Validation

`scripts/check_markdown_links.py` passes on the compute workstation. The row set was computed there by a text match over the claim-to-falsifier columns at main.
