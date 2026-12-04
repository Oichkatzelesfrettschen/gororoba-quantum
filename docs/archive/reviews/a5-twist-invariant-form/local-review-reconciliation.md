# Reconciliation of the local review round: pull request 1156

Head under review: 6b974c03b. Reviewers: codex (gpt-daybreak-blue-latest, high), grok, agy (gemini-4-hydrogen-high),
one brief. Fixes land in the commit after that head on the same branch ("reciprocal twists refute the G(Q) hypothesis at
k = 2"). Each finding is checked against the source or an exact rerun.

| # | Finding | Raised by | Check | Disposition |
|---|---|---|---|---|
| 1 | The open hypothesis "G(Q) = 0 for every non-scalar Q" is false at k = 2: Q = mu b b^T + (1/mu)(I - b b^T) has dim G = 1, F = 0 | codex, grok, agy (independently) | Exact rerun with the record's own form_dimension: diag(2,2,1/2), diag(2,1/2,1/2), diag(-3,-1/3,-1/3) and a rotated member give (dim F, dim G) = (0, 1); the control diag(2,1/2,1/3) gives (0, 0); the reciprocal twist at k = 3, 4, 5 gives (0, 0) | Fixed: section g_reciprocal in the record with a failing control and a tamper case; README, predictions outcome and ledger row A5-745 restated; hypothesis narrowed to k >= 3 |
| 2 | R(s) = 60(1-s)^2/(2+30s)^2 is the k = 5 formula; predictions.md says "levels k = 2..5 throughout" | codex, agy | The test already asserts the k = 3 operator differs from the formula | Fixed: README F3 scoped to k = 5; predictions.md keeps its committed text and records the correction in the review outcome |
| 3 | dim ker A_u = 1 + nullity L_u needs u nonzero | codex | u = 0 gives 2^k - 1 against 2^k + 1 | Fixed in the README; noted in the predictions outcome |
| 4 | Row D8: the involution fixes s = 1, so "a second magnitude" fails there | codex, grok, agy | partner(1) = 1 | Fixed in the table |
| 5 | Row D6: the annihilator is the top eigenspace of D_u only at a zero divisor; at a basis unit D_u = 0 | grok | L_(e_i)^2 = -I gives D = 0 | Fixed: verdict becomes partly |
| 6 | Row D10 needs W* W = I | grok | W = 2 I, E = 0 scales the Gram by 4 | Fixed: premise stated |
| 7 | Row D11: the real kernel counts Majorana zero modes, half as many complex modes | codex | 32 x 32 real skew matrix = 32 Majoranas | Fixed: wording |
| 8 | Row L22 evidence column empty; row D7 evidence cites the real form, not the Hermitian dilation | agy | Rows as read | Fixed: evidence columns |
| 9 | "A corollary of the commutation step of A5-736" overstates the dependence | grok | A5-736 concludes on definite scalar twists at two units; the shared piece is the line kernel of A_(e_i) | Fixed in the ledger row and the table preamble |
| 10 | Step 3 uses A_u^T = -A_u before citing it | grok, agy | README step 3 | Fixed: citation moved to step 3 |
| 11 | Ledger row A5-745 "includes" the ratio claim through "F1 to F5 held" | codex (grok and agy read the row as inside claims 1 to 4) | The row's evidence field names the predictions file; its claim field states no ratio | Boundary: the row's claim text is unchanged on this point; the evidence field legitimately cites the prediction file |
| 12 | validate lacks the s > 7/15 domain check; tamper set omits f3_ratio | agy | scripts lines 248-257 | Fixed for the domain check; the f3 tamper is covered by the existing paired control "ratio 15/289 at s = 9 against s = 4" (Boundary) |
| 13 | For non-symmetric M the a-part and the b-part of the pure block separate (symmetric against skew), so a != 0 forces Q scalar | grok | (Q A_u)^T = -A_u Q^T; the remaining terms are skew | Adopted as a proved remark in the README |
| 14 | agy: "G(Q) = F(Q) at k = 3 for every Q" and "G(t I) = R I off k = 2, t = +-1" are theorems | agy only | Prose argument not rechecked line by line; no exact enumeration covers every Q | Not adopted as proved: both stay hypotheses in the README, with the k >= 3 computations as support |
| 15 | New conjectures (classification at k = 2 up to automorphism; nullity of L_(e_1+e_10) = 2^(k-2); mutant stability) | grok, agy, codex | Not run beyond the reviewers' own computations | Outside this record; the k = 2 classification joins pool row MATH-335 |

No reviewer disputed claim 1 (the symmetric-form theorem at every level) or the encoding of the linear system.

## Advisor (last reviewer)

The Advisor concurred with dispositions 1 to 10, 13 and 14 and accepted the two Boundary calls. It required, and the
fix commit carries: the count of reviewers that found the family (three); the wording "F(Q) = 0 proved, G(Q) nonzero
proved by the displayed form, dim G = 1 computed on three members"; a literature sentence in row A5-745 scoped to
the works held and one reviewer's bounded search; and a check that no digest pin in the workspace names the changed
files (none does).

The reviewers' reports stay in the ignored local review directory; the works they named (Elduque and Perez 1996,
Elduque and Myung 1994) were not opened in this round.
