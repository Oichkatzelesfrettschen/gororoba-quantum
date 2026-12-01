# Review record: four-term coset blocks under B_t (MATH-305)

[The record](../../../evidence/a5-four-term-block-mutation/README.md) answers red-team item 9 of
[the SELECT sign-mutation review](../a5-select-sign-mutation/README.md). No arm of the 16 blocks moves under the B_t
design. The predicted motion of arm C on the input-0 coset fails, and after review the record shows it fails for every
pure two-flat operand of A_5.

## Reviewers

The owner chose grok and opencode (opencode-go/glm-5.3) as reviewers and agy gemini-4-neon-high as the red team, on one
brief at 386946c0b; the Advisor reviews last. All three found C1 (sign tables), C2 (arm laws) and C4 (the retained
members) to hold. grok replayed the laws in numpy (maximum bin difference 0) and the input-0 Gram exactly.

## Findings and dispositions

1. The scope sentence "a two-flat operand whose input-0 top vector has weight on e_0 would move C" is false (agy).
   Right multiplication by a pure unit is skew, so column 0 is orthogonal to the others for every pure two-flat
   operand, S G S = G, and C never moves; agy counted 0 of 1085 operands. Upheld: the README states the argument, and
   the record adds a census of all 1085 operands at t = -1 that requires orthogonality, S G S = G and no moved arm.
2. validate() left the record's sets and several stated values unguarded: the retained-record set, the (block, t)
   set, the coset kinds, the arm sets, the input-0 spectrum, the B12 c3 and C8 c3 flags and the 12-block detector count
   (agy, grok, opencode). Upheld: each is required; the input-0 spectrum is stored as integers.
3. The README tied the retained ideals to row A5-192, the two-term sign network; the four-term hardware row is A5-199
   (grok). Upheld.
4. On the input-0 coset the B_t matrix is -B S, not B S, and the C detector concerns selector slot 0, which is e_0 on
   the input-0 coset only (grok). Upheld: reworded.
5. block_item compared the arms of the A_5 design alone and checked degeneracy on the A_5 table only (agy). Upheld:
   it requires equal arm sets and checks both tables.
6. The self-test lacked a term-coset control (agy). Upheld: a control requires the entries k = n restored against a
   global sign. Matching the SystemExit message in the tamper tests (agy, low) is left as it stands, since each tamper
   changes one field.
7. The Reproduce block omitted the loader setting on the self-test lines, KINDS was unused, and the review record was
   empty (opencode). Upheld.
8. The README said the SELECT record compares ideal laws only; its P10 also read compiled regions, without the ftb_
   members (agy). Upheld: the scope says which reads this record leaves out.

## Advisor

The Advisor reviewed last.

1. The census claim held for the wrong reason on part of its population. Both designs feed each arm the same input,
   and the B_t circuit applies -B S. So an arm keeps its law only when S fixes its input up to sign, and on the 455
   operands with G = 4 I the top-vector arms take the eigensolver's choice. Upheld, by the Advisor's decisive check: the
   probe (1, 1, 0, 0)/sqrt(2) moves on all 455 degenerate operands. The README argument now separates the arms that
   keep their laws on every operand (C, D, D2, E0, E1) from those that need a simple top (T, F, N). The census requires
   no moved arm on the 630 simple-top operands and records the degenerate counts as an outcome.
2. "t = -1 stands for every t < 0" cited F5, which covers the 16 grid blocks only. Upheld: it cites A5-726.
3. The gates' seconds estimates predate the census. Upheld: re-measured.
