# Brief: kernel-limit tree record of gororoba-quantum PR 1384, later pass on resolved head 8a6f1a132

Read first: /tmp/work/.review-guides/AGENTS.md (the workspace guide), then /tmp/work/.review-guides/reviews.md, then
/tmp/work/AGENTS.md and /tmp/work/ci/AGENTS.md. Work read-only: change no file; never commit, push, submit to a
provider or start a cloud resource; spawn no subagents. The copy at /tmp/work is the commit 8a6f1a132 and holds no
Git history. Write your report as your final answer, under 150 lines.

Material, all under /tmp/work: scripts/a5_kernel_limit_tree.py (the producer), docs/evidence/a5-kernel-limit-tree/
README.md, predictions.md and result.json, tests/scripts/test_a5_kernel_limit_tree.py, rows A5-781 to A5-785 at the
end of docs/evidence/a5-exceptional-fibers/ledger.tsv, the entries core-a5-kernel-limit-tree* of ci/gates.json.
Context: docs/evidence/a5-nullity-transitions/README.md (statements 3 to 8, 15 and 23), docs/notes/cd_phase_degree.md
(recursion (R), Lemma 1), docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/README.md (A5-741).

## Earlier pass and its dispositions (read the head as it now is; do not re-report a fixed item unless the fix is wrong)

Two readers read b6ed5c031. Fixed in 8a6f1a132: (1) the 164 rank-0 second-order directions now carry certificates
of the whole kernel (validate requires 164); (2) A5-782 cited a nonexistent A5-771, now A5-781; (3) the quantum
readout paragraph now names the affine Z layer, marks the k-term encoding and the gaps as hypotheses, and states that
a swap test on P/d needs order 4^n shots; (4) the b-flip control reads nullity 3 at r = 3/7 as an upper bound; (5)
dead code removed; (6) the arc field is block_complex_rank; (7) the dropped-partner count is scoped to n = 1 to 10;
(8) the sesquilinear rank 3 is now required in the self-test; (9) the arcs check skew coefficients and K^T C(z_0) = 0;
(10) the README names which statements reduce to the nullity-transitions record (section "Relation to retained
records"); (11) the four directions outside pairs of the 20 zero-compression units are named and required; (12) the
two second-order planes are required to be complementary. Kept as boundaries: whether every second-order form lies
in the pencil span (statement 23 of the nullity-transitions record shows it for arcs of effective order at most 3)
and whether 164/200/20 is the rank stratification of one quartic Pfaffian (open conjecture, not computed).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Certificate lemma (README "Certificate", function certificate): the s^0 span of polynomial kernel vectors that
   reaches the nullity of A(s_1) at one rational s_1 is the limit of ker A(s) and fixes the generic nullity.
   Falsifier: a block-layout or head-extraction error, or a counterexample matrix.
2. E4 and E5 as now stated: 164 certified whole-kernel limits (degrees 0, 1, 2 on 4, 8, 152), 200 of nullity 0, 20
   planes in a complementary pair, four cancelling pairs with L_w K = 0. Falsifier: a README number with no require in
   validate, or a require that checks something else.
3. E6 every-n claim: the unrolled form, the indicator count per level (now required by sign_item) and the odd-m
   maximum follow from (R) and Lemma 1 at every n. Falsifier: a gap in that deduction.
4. E7 over Q(i): parsing of map-wm-qi.sing and of the arcs, the j^2 = -1 reduction, the real form, the jet-map
   valuations. Falsifier: a parse or reduction error.
5. Every README and ledger sentence has a require behind it. Falsifier: one that does not.

## Questions

- Defects with file:line, ranked by consequence; quantifiers wider than the loops.
- Conjecture where nothing is posited, each with a falsifier and its cheapest test.

Every finding cites a file:line or a theorem, marked proved, computed or hypothesis. You may read files only; no
interpreter run is needed.
