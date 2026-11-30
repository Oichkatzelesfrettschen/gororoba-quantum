# Review of the label-swap record (pull request 1093)

The owner chose no local reviewer and no red-teamer for this pull request. The Advisor reviewed last, together with
pull request 1091. Its findings and their resolution:

| Finding | Check | Outcome |
|---|---|---|
| The share law t^2 / (1 + t^2) may duplicate pull request 1090 | read ledger row A5-723 and the sub-loci README: A5-723 proves the law as the commutator-leg fraction on span_C(e_0, e_3) | narrowed: the README and ledger row cite A5-723 and claim as new only the label-swap algebra, the schedules by device and the requirements map |
| Equal CZ counts do not show a shared schedule | added the ordered CZ sequence per replica in virtual labels | changed the finding: ibm_marrakesh matched the pair-A count (130) but not its order; only ibm_kingston ran one pair-A schedule |
| The vanishing of the offset residual at \|t\| = 1 is elementary and over-read ("keeps its size") | equal rates make the two odds reciprocal for path-attached responses; an input-attached offset breaks it (now a record field) | rephrased in the README, commit and ledger row; "keeps its size" removed |
| L3 cannot fail, two self-test controls were tautologies, `commutator_sign` was unused | read the code | L3 labeled definitional; the two controls replaced by tampered-record controls (seven in all); `commutator_sign` removed |
| "Build host" was asserted for the timing | the first record was written on the owner's build host, against the owner's order of 2026-11-16 | the record is regenerated on the compute workstation and the README names that host |
| No review record | | this file |

## Hosted Codex round (head d9469a532)

| Finding | Outcome |
|---|---|
| P2: the record reported every prediction as held, but the offset clause of L5 (a product other than t^4 for any nonzero offset) fails at \|t\| = 1, as the record's own `offset_residual_vanishes_at_t1` shows | fixed: the README and ledger row A5-725 report six predictions held and the offset clause of L5 partly refuted at \|t\| = 1; predictions.md keeps its committed text |
