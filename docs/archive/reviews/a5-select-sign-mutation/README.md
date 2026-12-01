# Review: retained SELECT sign network under the scalar mutations (gororoba-quantum PR 1099)

Subject: `scripts/a5_select_sign_mutation.py`, `docs/evidence/a5-select-sign-mutation/`, ledger rows A5-726 (new),
A5-180, A5-182, A5-184 and A5-192, the hardware reinterpretation audit note, two on-demand gates and one map row.
Reviewers chosen by the owner: grok (local review) and agy `gemini-4-neon-high` (red team), on one brief written
from the workspace template, then the Advisor. Both ran read-only on the build host; `git status` was clean after
each run. agy reviewed head 1ebd2bd2d; grok reviewed head e2b083f8c, after the corrections to agy's findings.

## Red team (agy gemini-4-neon-high)

1. A5-184 claimed that the compiled circuits reproduce the recorded ideals, but the Tuna-17 side read only the case's
   `ideal_c`. Upheld. A5-184 now names the contrast agreement and states that its cQASM circuits were not
   simulated; the README says the Tuna-17 side checks the ideal contrasts, not the compiled circuits.
2. `region_law` skipped a gate that crossed the region boundary, and accepted a register bit written twice and a gate
   after a measurement. Upheld. Each case now raises an error; none occurs on the five records.
3. P10 skipped `kmap_skeleton`, and P7 and P10 skipped the five isolated reference circuits, without saying so.
   Upheld. Both are compared now: 348 members in P7 and 5,080 compiled member regions in P10.
4. Self-test control 4 had no mutant. Upheld. It now compares the t = -3 table with the columns of L^(-3), with the
   t = 3 table as the mutant.
5. Ledger wording:
   - A5-726 said every mutant moves the law, but the B_t SELECT under the A_5 oracle leaves blocks without i or j
     unchanged. Upheld; the row and README give the counts (19 of 19, 15 of 57, 23 of 89).
   - A5-726 put the double-precision comparisons inside a `proved` claim. Upheld; they moved to the basis, marked
     build evidence.
   - A5-180 omitted the cocycle-free departure, A5-182 and A5-192 did not cite A5-726, and audit lines 37 and 52 lagged
     behind. Upheld; all four are fixed.
6. Smaller defects, each upheld and fixed:
   - `bt_design_xor_moves` recorded the prediction instead of the observation.
   - P9a lacked a check that at least one member moves.
   - P5 did not check where the 4 agreeing entries sit.
   - The Tuna-17 batches were not checked for identical templates.
   - The K count of 473 held 6 duplicates; it is now 467.
7. Structural reason (question 1): a signed member's law depends only on the alignment bits of K, which every diagonal
   sign gauge keeps. Adopted in the README as the smallest reason for P8, with the note that the B_t design is
   sign-only and not a block encoding of L^(t).
8. Self-test control 9 (swapped arms) does not test a data-clbit permutation, and control 5 would pass a pure
   diagonal-gauge mutant. Acknowledged as a limit of those two controls. Control 5's mutant convention changes
   alignment bits and fails as intended, and the new crossing and double-write checks cover the region cut.
9. Leads, recorded and not checked here:
   - The cocycle-free ideal N_hat of the coset block holding {1, 18} may shift from -2 to -4 at t < 0.
   - A four-term block whose input coset holds 0 may move its cocycle-free arm C at t < 0. Checked in
     [the four-term block record](../../../evidence/a5-four-term-block-mutation/README.md): no arm of B12 or C8 moves.
   - The Ascella slice of A5-372 is settled by the congruence A5-693, since its probed indices avoid e_0.

## Local review (grok)

1. README swapped the selector-0 and selector-1 cases of the alignment-bit expansion. Upheld (checked against
   `closed_law`: the constant sign belongs to a selector-0 input that is the upper member). Fixed.
2. The module docstring still stated the original P8. Upheld; it now states the deviation.
3. A5-184 called the contrast agreement a property of the sign table at every t != 0. Upheld; the row now separates
   the readings, which are shared for t != 0, from the table, which is shared for t > 0 and up to S for t < 0.
4. `cocycle_free_changed_in_i_j` counted unchanged blocks too. Upheld; renamed
   `cocycle_free_changed_labels_as_expected`, with its meaning stated in predictions.md.
5. The README scope line limited the law statements to the grid after extending them. Upheld; reworded.
6. The xor_ba contrasts are -1 on all eight bins, so they cannot expose a bin permutation. Upheld; stated in the README.

grok confirmed claims 1 and 2 as proved, independently derived the alignment-bit identity, and found every self-test
control failing for its stated reason.

## Advisor

The Advisor reviewed last, after the two rounds above, and found the mathematics and the record sound. Its items, each
applied:

- `validate` pins the member count of each record (24, 65, 65, 97, 97, one isolated reference each) and the compiled
  region count (each non-reference member on every region, the isolated reference on one), so a silently skipped member
  fails the check.
- The alignment-bit mechanism, stated in the A5-726 claim, gets an executable check: the producer recomputes every
  signed member's law from the alignment bits alone, requires equality with the closed form for A_5 and every B_t
  table, and requires one flipped alignment bit to move each law; a self-test control does the same. The extension to
  every t != 0 rests on the B_t table depending on t only through its sign (P2), with both signs on the grid.
- The README "Consequence" section, A5-726 and A5-180 now name both comparisons: the sign-only B_t design built from
  each algebra's own signs reads A_5's law at every t != 0, while a B_t table placed in the SELECT that ran, under
  A_5's oracle, reads differently at t < 0 in the bins i and j.
- The gate estimates rise to 60 s (check) and 20 s (self-tests), reviewer names leave the A5-726 basis and the README,
  and the alignment-bit count reads per block (16 for the full map).

## Validation at the final head (1de38703f, compute workstation)

- `--out` then `--check`: matches; `--self-test` and `-O --self-test`: 11 controls.
- pytest of the test module: 9 passed.
- Pinned ruff format, ruff check and mypy: clean.
- `ledger.py --check`: exit 0; `check_markdown_links.py`: 1635 files resolve; `scripts/research_state.py --check`:
  353 claims, 670 acquisitions.

## Hosted review (Codex, one round on c9097e2c5)

1. P1, `scripts/a5_select_sign_mutation.py`: `product_table` computed the 1,024 independent basis products serially,
   against the repository rule that independent CPU-bound loops run through `parallel.py`. Upheld; the rows map
   through `parallel.ordered_map` in order (762f168df). `--check` reproduces the record byte for byte, and the
   self-test, pytest and pinned tools pass at that head.
