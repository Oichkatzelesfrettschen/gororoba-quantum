# Review record: VB sheets and the order of the jet obstruction (PR 1072)

Rounds, in the order the workspace guide sets (owner choice, 2026-11-29: codex and grok as reviewers, grok as red
team, with codex and agy Hydrogen as the red team only if grok's failed; grok's ran, so the fallback did not):

1. Local, at head 048c61d2a: `codex` on gpt-daybreak-blue at high effort and `grok` on the review brief
   ([brief.md](brief.md)), and `grok` on the red-team brief ([redteam-brief.md](redteam-brief.md)), all read-only;
   `git status` was clean in both checkouts after the runs.
2. A check of the hypersurface question at p (gcd of the four cubics, then Singular dimension and multiplicity),
   run before the fixes.
3. Fixes: 3c4bc398c, followed on the compute workstation by `--out`, `--check` (bytes equal) and `--self-test` of
   both scripts (3 of 3 each), ruff and mypy, Singular on order3-cubics-p.sing (`dim 8, mult 81`), the link check
   (every link resolves once the .sing file is tracked), tests/gororoba_quantum/test_pathion_evidence_table.py (17
   passed) and tests/scripts/test_results_index.py (16 passed, 1 failed: test_retained_tree_joins_completely, which
   fails the same way on origin/main there).
4. The Advisor last, on 3c4bc398c with the reconciliation above. Its findings and their fixes, in the commit after
   3c4bc398c:
   - the zero-jet mutant failed the p pass through a `not zero_jet` term rather than through the solver; the term
     is gone;
   - `--check` rewrote order3-cubics-p.sing and hashed its own output; the file is now written only under
     `--out`, and `--check` compares its bytes (a stale copy fails, measured);
   - the boosted counts, item 2;
   - the transfer sentence now keeps Tarski's principle for the rank and solvability statements and states that the
     gcd and the dimension at p are field-independent properties of rational polynomials whose real points may have
     smaller dimension.
5. Hosted Codex follows.

## Findings and dispositions

1. Pass flags weaker than their sentences: `boosted.pass = bool(items)`, `pairs.pass = len(low) > 0`,
   `p.pass = True`, `cubic.pass` on the solver match at p only, `sheet_is_bit3` accepting the inverse mapping,
   and the nullity-16 test reading "not nullity 12" (codex, grok, red team). Fixed in 3c4bc398c: each flag now
   tests the exact sentence (the order table row by row with 672 forms-zero pairs among 2352; all 36 basis jets and
   all 21 line points at p with the fixed jet obstructed; coker 4, A_zero, v zero on basis, value rank 4 and 16 of 16
   at all 672 pairs; ratio +-1 exactly nullity 16 with rank 26 and nullity-12 points at rank 28; u with bit 3
   clear and v with bit 3 set).
2. Boosted pairs counted each twin pair in both orientations, and the same point carried ratio r and 1/r (codex,
   grok). Fixed: x on the u sheet, primitive points, each (point, partner) once. Up to scale the old enumeration
   held 13440 distinct pairs (measured); codex's 17472 counts exact vectors, so the multiples 2 x + 2 x~ of the
   ratio-1 points count twice. The u orientation alone dropped the ratios +-1/3 and +-i/3, which the old run
   reached from the v orientation; BOOSTS gained (3, 1) and (3, -1), and the record keeps all 13440: 168 twin
   pairs, 1680 points, rank 28 at the 12096 pairs of eighteen open-orbit ratios and 26 at the 1344 of ratio +-1.
3. A5-716 refuted (grok, red team, independently): x = e_1 + e_9 + e_18 + e_26 with y = e_4 - e_12 - e_23 + e_31 or
   e_5 - e_13 + e_22 - e_30 is a zero pair of two nullity-12 points off their sheets with rank 26. Reproduced; the
   record gains the `off_sheet` section, A5-716 reads refuted, and A5-719 (open) asks which datum of the two ratios
   decides the rank.
4. "Not one cubic hypersurface" does not follow from value rank 4 (grok, red team; counterexample (c, xc, yc, zc)).
   Survives on new evidence: at p the four cubics have gcd 1 (pairwise coprime), so the zero set contains no
   hypersurface; their ideal has dimension 8 and multiplicity 81 in the 12 variables they use, a complete
   intersection of codimension 4. The red team's three-axis slice agrees. At the other 671 pairs the codimension
   is not computed, and the README says so.
5. The order-3 self-test passed a solver that accepts every jet (grok). Fixed in 3c4bc398c: a third mutant uses an
   accept-all solver, and the p-section mutant now must fail the p pass.
6. Reused labels P-M1, P-M2 (codex, red team). Boundary: the fences keep their text; PREDICTIONS.md states that the
   sheet fences are cited as P-S1 and P-S2, and the README and the ledger use those names.
7. Scope paragraph stopped at result 7 (codex). Fixed: results 1 to 9, with the generic-jet statements of result 9
   resting on the closed-condition argument; the transfer paragraph drops the superseded A5-705 (wording, item 4
   of the Advisor round).
8. "One prediction failed" (red team). Fixed: four predictions failed in whole or in part, named.
9. "14 of 16" outcome above its correction (grok, red team). Fixed with a pointer to the 06:50Z correction.
10. Serial nullity loops (grok, red team). Fixed: vb_two_terms, the boosted nullities and the cubic-section rank
    filter run through parallel.ordered_map.
11. The bit-3 rule restates the sheet in the split basis (codex, grok); the coordinate sign flip of bit-3 indices is
    an automorphism that keeps the bit (red team). No change; result 8 already names the sheet as the invariant.
12. Hypotheses not filed, kept here with their falsifiers: rank invariance under r -> 1/r (codex); mixed-term
    structure of the cubics (codex, grok); one orbit of the 672 cubic maps (codex); the rank-26 form-rank multiset
    (grok); proportional rank-24 pairs on opposite sheets (red team). The A5-718 costing of both reviewers (an
    unmeasured Groebner step) stands as the row's next step.

## Hosted Codex round and its parallel.py fix

The hosted Codex review raised one P1 thread. It found a CPU-bound construction loop over independent items that ran serially, against the parallel.py rule of AGENTS.md. The partner search of each VB element, the twin and boost construction of each u-sheet element, and the off-sheet rows now map through the pool, in element order.

Local review of the fix: `codex` on gpt-daybreak-blue-latest at low effort, with MCP servers off, and agy on gemini-4-neon-low as red team. Both read one brief, read-only, and `git status` was clean after the runs. Both found the same defect in PR 1071. The nested `ordered_map` inside a pool worker ran serially, because `parallel.py` gives each worker one slot. The fix maps the 21 derivation flows from the parent process. agy also named the three-item serial loop in `off_sheet_section` of PR 1072, which now maps through the pool too. Both reviewers judged the shared `vb` list in each item not worth changing, because pickle memoizes it once per chunk. Neither reviewer found any other defect.

Validation on the compute workstation (iqm-pin interpreter; PR 1071 used the binding built from gororoba-open 86af6ba6d):
- `--out` gave a record that differs from its predecessor only in `script_sha256`.
- `--self-test` rejected 3 of 3 mutants.
- `--check` found the bytes equal.
- ruff format, ruff check and mypy were clean.

Before the push, `--check` and `--self-test` ran on the committed heads, checked out clean on the workstation with no `--out`. Both records gave bytes equal with exit 0, and the self-tests rejected 3 of 3 mutants.

The Advisor reviewed last. It found that the first verification ran `--check` only after `--out`, so the check compared bytes the same run had just written. The clean check-only run above answers that finding. The brief lives in the session's ignored `docs/local/briefs/2026-11-29-parallel-threads/`, and its text is quoted in the findings above.
