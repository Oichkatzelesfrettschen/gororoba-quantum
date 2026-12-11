# Review of the A_5 relation bullet of the Casimir-like wormhole note

The change replaces the bullet "Explicit non-parallel with A_5 nullity strata" of
[the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md) and appends eight receipts to
the plan `casimir-like-wormholes`. Its tier, read by `workspace/review_tier.py`, is T2 (the note's earlier bytes are
pinned by sha256; structured data; over 100 changed lines). The edit follows an execution plan that `agy`
(`gemini-4-carbon-low`) wrote on the owner's request; its registry-boundary phase and its three-for-three line
constraint were not adopted (the claim has one home in the note, and the gororoba-math claims rows read the note at
their own pinned commit). The standing pair read one brief on head 2bef3c3d7: `codex` (gpt-6.2-sol, medium, read-only
sandbox, connected apps and plugins off) and `agy` (`gemini-4-neon-medium`), both limited to reading; both left the
tree unchanged. The Advisor read the reconciliation last.

## Findings and dispositions

Eleven findings, six from codex and five from agy, map onto ten items. The fixes are commits 48d5242a7 and 1efbeffa7.

1. "Exactly on the null cone" fails at y = 0, and the determinant does not fix the nullity (codex 2, agy 2). **Fixed**:
   the bullet states y != 0 and the Gram spectrum of row A5-612. Advisor: holds.
2. `r` is undefined and collides with the radius of `b(r)` (agy 3, codex 2). **Fixed**: `|x|^2 = sum x_a^2`. Advisor: holds.
3. "The same cone recurs" (agy 1, codex 4): the signature varies with the level. **Fixed**; the Advisor found that a
   first rewording cited the common kernel of the defects (A5-618) as the kernel of L_y, so the bullet cites A5-616.
4. "No boost acts covariantly" compresses A5-615 (agy 5, codex 4). **Fixed**: the covariance equation and its
   determinant argument, which restricts to a (3,1) subslice holding the boost plane (the Advisor's scope check).
5. The tetrad statement is pointwise and local (codex 3). **Fixed**. Advisor: holds.
6. The falsifier omitted `b(r)` and the stability spectrum (codex 5). **Fixed**. Advisor: holds.
7. `[R]` needs the explanatory record (codex 6). **Fixed**: the null-slice record is linked. Advisor: holds.
8. The receipts named rows A5-612 to A5-621 and said no record changed (codex 6, agy 5). **Fixed**: regenerated from
   the bytes of `origin/main`, each naming what its step's acceptance reads. Advisor: regenerate, do not hand-edit.
9. The plan-tracker runbook says a revalidation reruns the acceptance (codex 1, agy 4). **Fixed**, with two
   boundaries: besides the receipts of the merge, which refresh digests by inspection, the eight steps carry receipts
   from a rerun at 5f73eec9a. The self-tests, the record replays and 63 tests pass in the runner image; a full
   stability search reproduces the retained shooting section at all 326 leaves, and the Bronnikov mutant converges at
   the second map scale as well; gororoba-math `sh ci/check.sh` passes at 53ebc0759, whose Cataldo modules carry the
   digests the note cites. Each receipt names the documentary clauses it read. The boundaries: three closure-probe
   rows of the stability record stay unresolved across map scales, and one gap of the note's ledger, the femtometer
   comparisons, reads "clarified", outside the four dispositions its step names.
10. Conjecture (agy): the covariant rotations of the (3,1) subslices separate totally real triples from triples
    holding a complex line. **Refuted** after the merge: on each of the 20 frames (a, b, c; 26) with a, b, c among
    1, 3, 4, 5, 6, 7, the block constraints of `scripts/a5_null_slice_covariance_blocks.py` admit all 3 rotations and
    no boost (exact over Q; the full frame returns 8, 8, 0 as row A5-615 records). The prediction preceded the run.
