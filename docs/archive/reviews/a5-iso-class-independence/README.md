# Review of the independence of the 17 Iso classes

Pull request 1123 (ledger row A5-733): exact ranks in the weight pieces of Q(i)[s1..s9]/(J0 + (s2^K)) show the 17 selected
Iso -> N- classes independent in I/mI, so the A5-731 lift matrix is unique. The owner selected no local reviewer
(2026-12-01); the red team of pull request 1113 had computed the order-3 count independently. The Advisor reviewed last.

## Advisor verdict

The Advisor found the argument sound (clearing the unit, the truncation in s2, the weight-by-weight rank test) and the
record consistent with its predictions, and asked for: the germ read from the certified J_g of `unit.txt` rather than
typed in, with a control that changes a quadric coefficient (done); a control that exercises the J0 + m I rows, since
replacing a selected Pfaffian by the sum of two others is dependent among the selected rows alone (done: (1 + s2) times
another selected Pfaffian, congruent to it modulo m I, must lose exactly one class); this record; the A5-731 row and the
map row pointed at A5-733; and the identifier re-read before the push and the merge.
