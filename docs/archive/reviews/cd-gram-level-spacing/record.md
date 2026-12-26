# Review record: the level-spacing ratio and the fold

Tier T3 (`workspace/review_tier.py`). Brief: [brief.md](brief.md). Each finding carries its disposition. By the owner's
ruling of 2026-12-25 the opencode reader ran first and agy second.

## opencode auto-t3 (opencode-go iceman-contributor-free, without the high variant), on f4c978b59

The paid DeepSeek row was skipped under the allowance gate. A first run was stopped by the session's script limit
without a report; the second completed, exit 0, VERDICT proceed.

1. **Low: step 3 compresses the conjugation.** Confirmed. Fixed in 00712eef6, and corrected again after agy item 1.
2. **Low: X1 is cited for L_x'^T = -L_x'.** Fixed: the README names what X1 checks (the anticommutation, the antilinear form,
   the antisymmetry of M).
3. **Note: the full-sample test exceeds the pull-request budget** (25 s). Fixed: it is marked audit, and an unmarked
   counterpart reproduces the unit and DIII values of one stored sample.

## agy, Neon high, on 00712eef6

A first run exited 5 with a 159-byte report after another session created worktrees; it is kept in the session's review
directory. The second also exited 5 for branch-tracking entries alone, and its report is complete.

1. **Serious: wrong justification in step 3; conj overloaded.** Confirmed: c2 is imaginary because its e_0 coefficient is
   x_h + i x_(t+h), zero without half units, not because x_t is excluded. Fixed: step 3 names C, extended complex-linearly,
   and the half units.
2. **Serious: the fold restates the H_n-perp splitting of Biss, Christensen, Dugger and Isaksen (math/0702075).** Confirmed
   against the repository's note on the paper (Definition 3.1, Lemma 3.2, Proposition 4.1, Theorem 4.5). Fixed: the README
   cites it at the theorem, credits the reviewer's coordinate check, and narrows the novelty item to the spectral reading.
3. **Moderate: model gaps, the unit-versus-nested cancellation, the unit-on weight, the cross-reference.** The mixture split
   is confirmed from the stored samples (0.6457, 0.6424, 0.6563 with a half unit; 0.5782, 0.5824, 0.5825 without; nested
   0.0082, 0.0113, 0.0081 above split). Fixed: "Where the model falls short" adds the cancellation, the sparse-fold
   dependence, the reviewer's leaf-block experiment (labeled not reproduced) and the unit-on overwrite; item 3 states the
   8n weight and the unexplained gauss deficit; the evidence class and the moment-levels bullet are narrowed.
4. **Moderate: X3 checks only the diagonal blocks.** Confirmed. Fixed: the README cites X3 for the vanishing diagonal blocks
   alone and states the full-rank coupling as following from step 2, checked by a float computation and not by the record.
   The two sub-items need no change: sector_basis orthogonality and norm 2 are what X2's block equality would break, so a
   wrong basis fails X2 on every unit; and X1 at level 3, used by the folds at n = 4, is the moment-levels record's
   statement 4, an exact check at n = 3 to 7.
   The reviewer's leaf-block experiment (n = 8, 100 samples, not reproduced): replacing the DIII leaves of the nested model by
   Cayley-Dickson blocks B_5(y) of Gaussian operands lowered it by 0.018, more than 3.8 standard errors, while an independent
   border row for gauss-all moved it by 0.002. The README states the leaf choice as an open gap.
5. **Minor: singular-value pairs, real x, the unit-on overwrite.** Fixed in the README; the producer keeps its bytes, since
   the overwrite changes no verdict and predictions.md stays as committed.

## The Advisor, on 0774c4e86

The Advisor overturned no disposition and checked the corrected step 3 (K b = (b2, -b1) for imaginary b1, b2).

1. **The unmarked counterpart took 5.8 s under load.** Its two computations take 5 ms and 3 ms of CPU; the remainder is the
   shared load of result.json. Measured again at 2.3 s, under the 3 s of the audit marker; no further change.
2. **ci/test_seconds.tsv conflicts with PR 1481.** Both insert after the same row; the second merge resolves it on a merge of
   origin/main, and its checks are read on that head.
3. **The pull-request body predates the fixes.** Fixed: the body cites the splitting, the split-family gap and the test counts.
4. **Full lanes on the final head.** Fixed: the link checker, lint and types ran on the final head.
5. **Reviewer credit and an unreproduced experiment in the README.** Fixed: the README keeps evidence labels only; the
   experiment moved to this record; the coordinate notation reads K (-u + v).

## Codex, one hosted round, on 758464209

1. **P1: unmarked tests compare the retained source digests** (AGENTS.md, record integrity on bounded fixtures). Confirmed.
   Fixed: the validate tests, the tamper cases included, run on a copy of the stored record carrying the present digests;
   the digest comparison is one audit test, beside the core-cd-gram-level-spacing gate.
