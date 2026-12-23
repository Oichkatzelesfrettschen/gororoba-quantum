# Review of the kernel-limit tree record

Pull request 1384 adds [the kernel-limit tree record](../../../evidence/a5-kernel-limit-tree/README.md): the producer
`scripts/a5_kernel_limit_tree.py`, its result, predictions and tests, ledger rows A5-781 to A5-785 of
[ledger.tsv](../../../evidence/a5-exceptional-fibers/ledger.tsv), two gates and a map row. `workspace/review_tier.py`
reads T3.

## Readers

| Pass | Reader | Route | Head read | Brief | Report |
|---|---|---|---|---|---|
| 1 | `agy` on `gemini-4-neon-low` | `workspace/agy-review.sh` | b6ed5c031 | [brief-pass1.md](brief-pass1.md) | [review-agy.md](review-agy.md) |
| 1 | `opencode-go/subq-savant-1.4-free#high` | `workspace/opencode-redteam.sh`, first model of the free order | b6ed5c031 | [brief-pass1.md](brief-pass1.md) | [review-savant.md](review-savant.md) |
| 2 | `vibe` on `mistral-5-0-flash` (owner's choice) | vibe in tmux through the review sandbox, from a launcher draft still under review | 8a6f1a132 | [brief-pass2.md](brief-pass2.md) | [review-mistral.md](review-mistral.md) |
| Delta | `agy` on `gemini-4-neon-low` (owner's choice) | `workspace/agy-review.sh` | 8a6f1a132..4f1364cc0 | [brief-delta.md](brief-delta.md) | [review-agy-delta.md](review-agy-delta.md) |
| Hosted | Codex, round 1 of 1 | `workspace/codex_review_request.sh` | 22120cd30 | the repository guide | one inline thread on the pull request |

The Savant reader ran no interpreter; its session denied Python and the workspace files outside the worktree, so its
computed verdicts read `result.json`. agy reran `--check`, both self-test modes and the tests. Mistral 5 Flash read
files and ran read-only shell commands in the sandbox copy; the run took about 7 minutes, and the plan meter of the
pane footer read 3 percent. Paths in the retained briefs and reports read WORKTREE, WORKSPACE, INFRASTRUCTURE and
SCRATCH.

## Findings and dispositions

Pass 1 fixes are in 8a6f1a132 and pass 2 fixes in ba9e89a20; the Advisor fixes are in fa5dff9e2 (this record) and 4f1364cc0 (ledger, README timing).

| Finding | Disposition |
|---|---|
| agy 1, Savant 1, Savant 6: the 164 second-order directions of rank 0 carried no certificate, so "keep the whole kernel" and A5-782's "nullity 8 along the line" rested on one parameter | Fixed in 8a6f1a132: `direction_item` certifies the whole kernel there and `validate` requires 164; degrees 0 on 4, 1 on 8 and 2 on 152 |
| agy 1 (part): only 4 of the 164 satisfy L_w K = 0 | Fixed in 8a6f1a132: required and named (e_1 + e_10, e_2 - e_9, e_17 + e_26, e_18 - e_25) |
| agy 2, Savant 3: A5-782 cited A5-771, which does not exist | Fixed in 8a6f1a132: A5-781 |
| agy 3a: the readout paragraph omitted the affine Z layer | Fixed in 8a6f1a132 |
| agy 3b: a swap test on P/d reads tr P P' / d^2, so it needs of order 4^n shots | Fixed in 8a6f1a132: stated with d = 2^(n-2) |
| agy 3c, Savant quantum (ii): "a gap fixed by y_0" was unproved and undefined | Fixed in 8a6f1a132: the projector gap is the smallest nonzero singular value of L_(y_0); no bound in n is claimed |
| Savant quantum (i): a poly(n) block encoding needs k = poly(n) terms | Fixed in 8a6f1a132: marked hypothesis, with the condition |
| agy 4a: the b-flip control read generic nullity 3 without a certificate | Fixed in 8a6f1a132: nullity 3 at r = 3/7 bounds it above, and the README says at most 3 |
| agy 4b, Savant 7: `complex_span_rank` was dead code | Fixed in 8a6f1a132: removed |
| agy 4c: `block_rank` stored the real rank beside complex-rank prose | Fixed in 8a6f1a132: `block_complex_rank` |
| Savant 2: the mutant count 2^(2n-1) was stated "at each n" | Fixed in 8a6f1a132: n = 1 to 10 in the README and A5-783 |
| Savant 4: A5-785's "odd complex rank 3" was not computed by the record | Fixed in 8a6f1a132: the self-test requires rank 3 |
| Savant 5: sentences without a require: C_20 n C_30 (from A5-741), the left kernel K^T, "takes seconds", the per-level indicators | Fixed in 8a6f1a132: attributed to A5-741; `validate` requires K^T C(z_0) = 0 and skew coefficients; the timing is a measurement (7.3 s with two workers on the final head, inside the gate's 10 s); `sign_item` requires the per-level count |
| Savant 7: six controls | Boundary: a confirmation, not a defect; `self_test` appended six, as the README said; no change (seven after the Codex fix) |
| Savant 7: `frame()` recomputed for each of the 930 directions | Fixed in 8a6f1a132: cached |
| agy novelty, Savant novelty: E3 reduces to statements 4, 5 and 8, and E4 and E5 extend statement 15 of the nullity-transitions record | Fixed in 8a6f1a132: section "Relation to retained records" |
| agy conjecture 1: the 4 constant whole-kernel directions are the cancelling pairs outside the 20 units | Fixed in 8a6f1a132: computed and required (it holds; e_1 + e_10 is y_0 itself) |
| Savant C2: the two second-order planes are complementary | Fixed in 8a6f1a132: computed and required |
| agy conjecture 2, Savant C1, Mistral a: every C2_w lies in the pencil span | Boundary: statement 23 of the nullity-transitions record shows it for arcs of effective order at most 3; the 384 are not tested, and "Scope and limits" names it open (ba9e89a20) |
| Savant C3, Mistral b: 164/200/20 as the rank stratification of one quartic Pfaffian | Boundary: not computed; named open in "Scope and limits" (ba9e89a20) |
| Mistral 1: the whole-kernel degree split had no require | Fixed in ba9e89a20 |
| Mistral 2: "one at a level" misplaced the length of the single indicator, which is k - 1 | Fixed in ba9e89a20: README and A5-783 name the length j of each indicator; predictions.md keeps its recorded text |
| Mistral 3: "the diagonal of L_(e_m)" is zero for m != 0 | Fixed in ba9e89a20: the sign factor D of L_(e_m) = X^m D |
| Mistral 4: the traces {0, 2, 4} included self-pairs | Fixed in ba9e89a20: traces over distinct planes, {0, 2}, required; the prediction's 4 recorded as a deviation |
| Mistral 5, Mistral c: the nullity of the 514 rank-8 directions was computed and never required | Fixed in ba9e89a20: nullity 0 on all 514 required and stated |
| Mistral robustness: an index-0 C entry would wrap, and arc strings are parsed without the character filter | Boundary: both inputs are bound by sha256 in `result.json`, so a changed input fails the replay |
| Mistral d: half the valuation sum equals the ten-Pfaffian order on the iso arc too | Boundary: the iso arc is outside the four, named in "Scope and limits" (ba9e89a20) |
| Advisor 1: A5-781's evidence column still read traces 0, 2 and 4 | Fixed: traces of distinct projectors 0 and 2; predictions.md keeps its recorded text, and the README deviation states the change |
| Advisor 2: the 4.4 s timing was measured before the 164 certificates | Fixed: remeasured at 7.3 s with two workers on the final head (`/usr/bin/time`, 78.7 MB peak) |
| Advisor 3: the pull-request body described b6ed5c031 | Fixed: rewritten for the final head |
| Advisor 4: this record named a private pull request and the credential route, called the pass-2 launcher reviewed, and labeled a confirmation refuted | Fixed in this record |
| Advisor 5: the pass-2 fixes had no reader | Boundary: the owner is offered a further reader on the final head before the hosted round |
| Advisor 6: the ledger ids against main and other branches | Fixed: main ends at A5-772, and no other remote branch holds A5-781 to A5-785 |
| Advisor, not blocking: the pencil-span test and the iso arc cost seconds | Boundary: named open in "Scope and limits"; left for the follow-up row of the tree at the remaining incidences |
| agy delta 1: the record attributed every Advisor fix to one commit | Fixed in the commit that adds this row: fa5dff9e2 and 4f1364cc0 named |
| Codex P1: A5-785 stated the second-order form K^T A_1 X for every polynomial matrix, and on diag(J, s^2 J) it vanishes while the limit is 0 | Fixed: A5-785 and the README restrict the order-by-order forms to linear pencils, as on every line of the record, and name the quadratic term K^T A_2 K; a self-test control runs the counterexample. An Advisor read of the first fix (8eaccc1c1) found it widened the row to a form the producer never computes, with a check that could not fail, so the narrowing replaced it |
