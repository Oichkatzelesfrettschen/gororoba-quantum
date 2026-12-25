# Review record: exact zero divisors of level 5 in the note on surreal numbers

Subject: [the note](../../../notes/topics/surreal-number-core-and-valuation-law.md), D5 and D6, with
`scripts/surreal_derive.py` and `tests/scripts/test_surreal_core.py`; pull request 1469. The proofs it cites are in
gororoba-math pull request 443, whose record is
`docs/archive/reviews/level-five-zero-divisor-criterion/record.md` there.

Rounds:

1. agy on Helium (medium), read-only, at 0bbffde45. The launcher ended with exit 5: during the run another
   session added a worktree entry to the shared repository configuration, the one line its state file shows. The report
   is complete and the tree stayed clean.
2. Fixes in 3d7550b91.
3. opencode on iceman-contributor-free, read-only, at 3d7550b91, with the dispositions of round 1: verdict proceed.
4. The Advisor, on 7ece8060e: the change passes 300 lines, so tier T3 owes a Neon pass and the T3 reader.
5. agy on Neon (high), read-only, at 9c3c4859b: the same exit 5, over another session's branch deletion; the report is
   complete and the tree stayed clean.
6. opencode on deepseek-v4.1-flash (high), the reader of T3, read-only, at b9bd279da.
7. The Advisor, on af6510c79: the dispositions stand, and this record gains the rows and commit ids it lacked.
8. The hosted Codex round, at a7f6c42ae: one finding.

| Finding | Source | Disposition |
|---|---|---|
| level_five_sharp passes without the s_0 side and with 2 N(b') or 4 N(b') as the bound | agy | Fixed in 3d7550b91: an equality case and a near miss with unequal halves, in both orders. Each is rejected |
| "Open" omits the unscreened paragraphs and the missing Lean proof of Corollary 3 | agy | Fixed in 3d7550b91 |
| a sentence on the residue condition stands under "Open" | agy | Fixed in 3d7550b91: moved to D5 |
| L1 and its sharper form share one name; the index map, m, the real parts in the proof over K and the criterion of A_4 are implicit | agy | Fixed in 3d7550b91 |
| the 95 percent bound is one-sided, and the second reading of the sample was not blind | agy | Fixed in 3d7550b91 |
| conjecture: the coordinate valuations for q_0 or s_0 different from 0 | agy, opencode | Boundary: two forms proposed, neither proved; the question stands under "Open" |
| the letter v names a vector and the valuation in D6 | opencode | Fixed in 7ece8060e: the vector is y |
| "the 14 pure coordinates of (a, b)" reads as 14 in all | opencode | Fixed in 7ece8060e: 14 of a paired with 14 of b |
| the Lean theorem of L1 states L1' | opencode | Fixed in 7ece8060e: the first mention says so |
| the equality family is claimed at every member and checked at one | Advisor | Fixed in 9c3c4859b: the note gives G = 0 on the family, and d6 holds three members |
| the second reading of the sample stopped at 900 characters a paragraph | Advisor | Fixed in 9c3c4859b: the five longer ones are read to the end and hold no precise statement |
| seven weaker forms of level_five_sharp pass every check | Neon | Fixed in b9bd279da: three regular elements between each law and its weaker form, and m = 301/100. Every mutation tried is rejected |
| the second example of Corollary 2 does not need the freedom at equal valuations | Neon | Fixed in b9bd279da: p = e_1 + e_2, q = 0, r = s = e_1 needs it, and the note says what the old example shows |
| "Corollary 3" without its statement, and the Lean theorem covers its algebraic part alone | Neon | Fixed in b9bd279da |
| "Open" omits the metadata and counts the 200 read paragraphs | Neon | Fixed in b9bd279da |
| L1', L2, L3 and Corollary 3 are not sufficient for q_0 or s_0 different from 0 | Neon | Added in b9bd279da under "Open", with a regular element in d6 |
| conjecture: bivector valuations with equality of the dominant one decide the open case | Neon | Boundary: necessity is argued, sufficiency is not; kept in the ledger row |
| the third law with norms in place of two areas passes every check | opencode T3 | Fixed in 6d9632700: a regular element with <p, s'> != 0 |
| the open question includes the vectors of Q(z) = 0, which the proof of D4 settles | opencode T3 | Fixed in 6d9632700: narrowed to G(z) = 0, and Corollary 2 says why |
| the regular element under "Open" breaks Corollary 3 itself | opencode T3 | Fixed in 6d9632700: one with equal norms, which keeps all three laws |
| nine named elements for eleven, and no element breaks the first law alone | opencode T3 | Fixed in 6d9632700 |
| e_k names two bases, T1 and T2 are read for 14 coordinates, and the criterion stands after Theorem 1 | opencode T3 | Fixed in 6d9632700 |
| three more weak forms pass: <p, q'>, <r, s'> or <r, q'> dropped from one area | session | Fixed in 6d9632700 and af6510c79: each regular element runs with the halves in both orders. All 30 mutations tried are rejected |
| the theorem on the real parts also assumes a domain and a compatible order | opencode T3 | Fixed: the clause names both |
| 303 hits and 203 paragraphs of model thoughts read as two counts of one thing | agy | Fixed: the first count names the second |
| 79 undecided rows and 17 unverifiable attributions of the screen stay open | Neon | Boundary: the table of verdicts states both, and no statement of the note rests on them |
| the named and regular elements of d6 run exact ranks in serial loops without a recorded time | Codex | Fixed in 98f17403a: 34 ranks took 150 to 190 ms, over the exemption of 100 ms, and run through ordered_map |

The first reader of the proofs conjectured q_0^2 <= 2 N(b') and stated Corollary 3 of D6; the note credits both.
