# Review record: the known valuation conditions are not sufficient

Subject: [the note](../../../notes/topics/surreal-number-core-and-valuation-law.md), Corollary 3 of D4, D6 and "Open",
with `scripts/surreal_derive.py`; pull request 1485. The proofs it cites are in gororoba-math pull request 456, whose
record is `docs/archive/reviews/level-five-necessary-conditions/record.md` there.

## Predictions

Each was written before its run.

| Prediction | Outcome |
|---|---|
| e_1 + e_10 + e (e_8 + e_19 + e_28) has rank 32 and meets every condition then known | holds |
| a pattern of at most two coordinates in each half meets the conditions on the terms and has inconsistent signs | holds: three halves on two units |
| four halves on three common units admit balanced signs | fails: the coordinates of the product exclude such signs |
| balanced signs are not sufficient for some pattern with up to four coordinates in a half | holds: a numerical search suggested the pattern of the note, and the proof there is exact |
| x' = p_1 e_1 + q_0 e_8 + q_2 e_10 + r_1 e_17 + s_0 e_24 with v(q_0) = 2 v(r_1) is regular and meets the whole list | holds at p_1 = 1 - 5 e / 4; at the first choice, 1 + 5 e / 4, the inequality for <a, b> fails |

## Rounds

1. agy on Helium (medium), read-only, at 42d00d9f9.
2. Fixes in 0382c0b1c.
3. opencode on iceman-contributor-free and on beam-contributor, read-only, at f13851038, with the dispositions of round 1.
4. Fixes in 76a2ea986.
5. agy on Neon (high), read-only, at 76a2ea986, with every disposition above.
6. Fixes in ccab2253e.
7. opencode on iceman-contributor-free (the weekly allowance of deepseek-v4.1-flash was spent), the reader of T3,
   read-only, at ccab2253e.
8. Fixes in cb48dfeb0.
9. The Advisor, on cb48dfeb0 and on 88b6dc04e of gororoba-math.
10. Fixes in 6ca784df4.
11. The hosted Codex round, at bb11ec61f: two findings.
12. Fixes in the commit that adds this line.

| Finding | Source | Disposition |
|---|---|---|
| seven mutations of the check of Corollary 4 survive | agy | Fixed in 0382c0b1c: the script checks the identity behind it on elements where every term differs from 0 |
| a wrong M in that check survives | opencode | Fixed: the identity is checked on the named elements as well |
| the script says that two patterns have no vanishing product and does not compute it | agy | Fixed in 0382c0b1c: the text names the proofs of the note |
| the proof of Corollary 4 skips N(a) > N(b) and the sign of its left side | agy | Fixed in 0382c0b1c |
| the balanced element meets Corollary 4 vacuously | agy | Fixed in 0382c0b1c: the real part of G = 0, proposed by the reader of the Lean modules, excludes it, and x' takes its place |
| conjecture: a common zero of the least terms at a smooth point, or after a blow-up | agy | Adopted in part: x' shows that a common zero does not suffice; the blow-up stands as the closing remark of D6 |
| Corollary 4 is checked on halves of different norm alone | opencode | Fixed: on every zero divisor among the cases with Q(z) != 0 |
| the valuation forms of Corollary 4 are not evaluated | opencode | Boundary: `Tower.val_re_mul_nrm_le_of_mul_eq_zero` proves the form with alpha and beta, and the note the coordinate form, by the ultrametric inequality |
| the inequalities of Corollary 3 fail at other elements with the valuations of x and x' | agy, opencode | Boundary: the note states them at x and x', and the regularity for every element |
| the regularity of all elements with these valuations is broader than the samples | opencode | Refuted: it follows from the formulas for G(z), and no sample carries it |
| thresholds and quantifiers of the checks can be weakened | opencode | Boundary: such an edit removes a check |
| x' needs e > 0: for negative e the inequality for <a, b> fails | agy (Neon) | Fixed |
| wrong bounds between X and Y, wrong comparisons in Corollary 4, signs balanced on part of the equations, and an added Im G survive | agy (Neon) | Fixed: a regular element for each bound that breaks it alone, the sides of Corollary 4 at two elements by hand and a failure with a positive right side, two patterns of four halves, and the real part of G by the bivectors on every element. Eleven mutations fail, and the unchanged script passes |
| "Open" names Corollary 3 where x' meets its inequalities alone, and the terms of the last eight coordinates are misnamed | agy (Neon) | Fixed |
| an exact list for coordinates in one plane, with q_0 and s_0 free | agy (Neon) | Adopted as Corollary 5 of D6, with the proof written out and the product checked on 40 elements |
| conjecture: a criterion for every element through a complex scalar t with m^2 = t g.g | agy (Neon) | Boundary: unproved; the exact list stays under "Open" |
| the proof of Corollary 4 uses v(s_0) > v(q_0) without a reason | opencode (T3) | Refuted: the supposition that v(q_0) + v(a) is less than v(s_0) + v(a) gives it; the sentence now says so |
| 3 nu kappa in place of 4 nu kappa survives | opencode (T3) | Refuted: the reader ran the bound alone; the script stops at the identity |
| the positivity of G and Q at x needs the sizes of r_3 and s_4 | opencode (T3) | Fixed |
| the signed pattern needs a_1 or b_2 different from 0 | opencode (T3) | Refuted: both have valuation 0 |
| new exact ranks run one by one | Advisor | Fixed: they join the pooled cases. The identity of Corollary 4 runs through the pool too; the pattern checks (33 ms), the bounds on the zero divisors (48 ms) and the products on the plane (15 ms), measured on the build host, stay serial |
| the identity is checked on fewer elements than the note says | Advisor | Fixed: the note names the elements with halves of real part 0, and the script requires the count |
| the common zero of the least terms is called necessary without a proof | Advisor | Fixed: the proof stands in D6 |
| the pull request has no hosted run, and its pins follow the merge of the Lean modules | Advisor | Order of landing: gororoba-math PR 456 merged first, and its files keep the bytes the note names; the hosted lint, types and spelling checks pass, and the tests ran on the build host, since the hosted checks run none |
| the balanced element has v(s_0) = 0, so T2 does not exclude its valuations; e_1 + e_8 + e_24 + e_26 has them and G = 0 | Codex | Fixed: the exclusion is stated for v(s_0) > 0, and the second element is a named case |
| the 40 elements of the plane are seven, with m = u_1 on each, so a wrong index passes | Codex | Fixed: 40 distinct elements on which no two coordinates agree throughout, and G by hand at e_1 and 2 e_8; every exchange of one index for another fails |
| the kernel elements of D6 have one coefficient for every kernel vector, by the same slip modulo 7 | this change, after the Codex finding | Fixed: coefficients that vary, 51 distinct elements in place of 42 |
