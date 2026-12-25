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
4. Fixes in the commit that adds this record.

| Finding | Source | Disposition |
|---|---|---|
| seven mutations of the check of Corollary 4 survive | agy | Fixed in 0382c0b1c: the script checks the identity behind it on elements where every term differs from 0 |
| a wrong M in that check survives | opencode | Fixed: the identity is checked on the named elements as well |
| the script says that two patterns have no vanishing product and does not compute it | agy | Fixed in 0382c0b1c: the text names the proofs of the note |
| the proof of Corollary 4 skips N(a) > N(b) and the sign of its left side | agy | Fixed in 0382c0b1c |
| the balanced element meets Corollary 4 vacuously | agy | Fixed in 0382c0b1c: the real part of G = 0, proposed by the reader of the Lean modules, excludes it, and x' takes its place |
| conjecture: a common zero of the least terms at a smooth point, or after a blow-up | agy | Adopted in part: x' shows that a common zero does not suffice; the blow-up stands as the closing remark of D6 |
| Corollary 4 is checked on halves of different norm alone | opencode | Fixed: on every zero divisor among the cases with Q(z) != 0 |
| the valuation forms of Corollary 4 are not evaluated | opencode | Boundary: `Tower.val_re_mul_nrm_le_of_mul_eq_zero` proves them |
| the inequalities of Corollary 3 fail at other elements with the valuations of x and x' | agy, opencode | Boundary: the note states them at x and x', and the regularity for every element |
| the regularity of all elements with these valuations is broader than the samples | opencode | Refuted: it follows from the formulas for G(z), and no sample carries it |
| thresholds and quantifiers of the checks can be weakened | opencode | Boundary: such an edit removes a check, and no wrong formula passes by it |
