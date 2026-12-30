# Adversarial review brief: FS-4 v2 narrows to an absolute-scale calibration (gororoba-quantum PR 1385)

Read first: AGENTS.md, then AGENTS.md (its "Code Review Rules").
Working directory and only target: the branch worktree (branch tess/fs4-v2-scale-calibration, head 591b591e5, base origin/main).
Diff: `git diff origin/main...HEAD`. You may run `python3 -m pytest -q -p no:cacheprovider tests/test_tess_fs4_v2_scale_check.py`.

Purpose: FS-4 tests how deep unrecovered known bodies sit below their predicted forced score. A proposed v2 prediction
replaces v1's coefficient 13.72 with a per-core injection response. The change records that, on sector 19, v2 is no better
than a constant rescale of v1, and keeps v1. New: docs/evidence/tess-tglc-star-model/fs4_v2_scale_check.py, its output
fs4-v2-scale-check.json, the record fs4-v2-scale-calibration.md, a pointer in in-grid-forced-scores-results.md, and
tests/test_tess_fs4_v2_scale_check.py.

## Claims (falsify each)
1. The script implements the stated v2 response (mean of peak_score / factor over a core's injections at factor 1 or more,
   finite peak, at least two per core, 0.91/1.43 unit on CCD 4), the stated core rule ((column - 45) // 256, (row - 1) // 256),
   and the stated scored and fit sets, on the right columns of the three input tables.
2. The P-core reading ("holds" when v2's rms error exceeds 0.8 x the constant rescale's and r < 0.5; "against" when both
   reverse; "mixed" otherwise) is the rule the record states, and "holds" on both CCDs is what the tables give.
3. The record states nothing wider than the script decides: no claim beyond sector 19, CCD 3 and CCD 4, and no "proved".
4. The self-test control can fail: a sample whose forced scores follow the core response reads "against", and the tests fail
   when either half of the rule is replaced by a constant.
5. Empty or missing inputs reach a failure, not a silent verdict: a core with fewer than two finite copies, a blank peak,
   an empty fit set, a CCD with no scored body.

Push hardest on claims 1 and 5: a row the filters drop or keep for the wrong reason (an anchor name that does not match,
a verdict column holding FS-1 in another form, a factor column of another unit), a division by zero or an empty median that
turns into a number, and a Pearson r over a set different from the one the record names.

Rules: read only; change no file; start no provider job; spawn no subagents. Report a private fact by category and
location. Output: per claim, holds or fails with file:line and the input that breaks it; then other defects, most
severe first. At most 900 words.
