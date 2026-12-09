# Even root count, finite-part negative index and odd throat gauge (PR 1198): local review

The standing reviewer pair read one brief at head b8396bf7f: codex `gpt-daybreak-blue-latest` at medium, and agy
`gemini-4-neon-medium` as red team. Neither changed a tracked file.
- Both confirmed that E1 to E5 sit in 83cd86143 and that the pre-run text is unchanged since.
- Both confirmed Lemma 1 (the Frobenius coefficient and the cancellation of the 1/y throat term) and Lemma 2 with its
  consequence; codex reduced c2 and -d symbolically for arbitrary real stiffness and found c2 = (3y^2 + 4)/(2 (1 + y^2)^3)
  and -d/c2 = 4 (3 y^2 + 4)/9, both positive (reviewer computation, not retained).
- Both replayed throat-structure.json byte for byte and matched every count, modulus and endpoint to the JSON.

| Finding | Reviewer | Disposition |
|---|---|---|
| The results text calls the phase factor E/\|E\| analytic; it is not holomorphic. The count holds because E/\|E\| carries the boundary argument of the analytic, nonvanishing E, whose winding is zero | codex | fixed: the results text states the winding argument, and the record key reads `outer_factor_analytic` |
| `count_item` writes wall-clock times into every row, so the record is not byte-stable | codex, agy | fixed: times go to stderr; the fourth run writes identical bytes twice, and every other field equals the third run's |
| The item-5 reduction omits escape to infinity, a nonzero limit at C*, and the uniformity of facts 1 to 3 in C | codex, agy | fixed: the stop report names all four routes and the needs they add (uniform root bound, limit s -> 0, facts at every C) |
| The gauge note gives X and delta u^y shifts of one sign under opposite conventions, and calls the g_ty restoration an integral of xi | codex, agy | fixed: X -> X - r0' xi under the convention of delta u^y -> delta u^y + s u^t xi, and the first-order equation for the time displacement is written out; the conclusion stands |
| "The throat admits one regular solution"; indices 0 and 3 give two, one of them even | agy | fixed: one regular even solution |
| gamma = +0.514 cites a record absent from the branch | agy | fixed: main, with the record, is merged in and the note links it |
| The points column does not name its discretization | agy | fixed: the larger of A and B |
| The throat facts were retained at three C while the notes applied them at every C; the H4 norm was cited for C where no record carries it; `throat_structure.py` looped serially over independent closures; item 2 had no closing artifact | Advisor | fixed: the producer runs the 14 counted C and C* through `ordered_map` and records c2 and d free of C and c1, c0 affine in C, so the facts hold for every real C; the H4 sentence names C* and leaves 13/4 and 16/5 conditional; `outer-tail-remainder-bound.md` is the item-2 stop report |
| `closure_dependence` runs its independent coefficient checks serially | hosted Codex (head 887c2523f) | fixed in 369f2865c: `dependence_item` runs through `ordered_map`; the record is unchanged byte for byte |
| The item-5 report says the bracket has no bounded second derivative in kappa; the kappa^2 ln kappa term of ln(B/A) enters the bracket Q - P c_mu kappa^(2 mu) g only at kappa^(2 mu + 2) ln kappa | hosted Codex | fixed in 369f2865c: the report states that F+ is C^2 (mu > 2) and names the missing enclosures (inner Q, P and derivatives, outer remainder) as the obstruction to the radius |
| The norm at C = 16/5 is retained (-4.1064 in continuation.json), not unchecked | hosted Codex | fixed in 369f2865c: the note cites it, and 13/4 stays conditional |
