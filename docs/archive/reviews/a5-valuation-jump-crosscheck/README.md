# Review record: valuation-jump cross-check against the surreal_algebra_py binding (PR 1071)

Rounds, in the order the workspace guide sets (owner choice of local reviewers, 2026-11-29: codex):

1. Local: `codex` on gpt-daybreak-blue at high effort, read-only, at head 1409aaf13 (the branch with origin/main
   merged), on the brief in [brief.md](brief.md).
2. Fixes: 430a5e4fc, followed on the compute workstation by `--self-test` (3 of 3), `--out`, `--check` (bytes
   equal), ruff format, ruff check, mypy, the link check, and scratch modules for the broken-import and
   pure-Python cases.
3. The Advisor last.
4. Hosted Codex follows.

## Findings and dispositions

1. The record did not bind the loaded module, so a pure-Python stand-in reusing the reference table passed
   `--check` (codex, serious, reproduced by the reviewer). Fixed in 430a5e4fc: `binding()` requires a compiled
   extension (`importlib.machinery.EXTENSION_SUFFIXES`), the record carries `binding_sha256`, and `--check`
   names both digests when they differ. The stand-in now stops with exit 1.
2. A present module that raised ImportError read as absent and exited 77 (codex, serious). Fixed in 430a5e4fc:
   only ModuleNotFoundError with `name == "surreal_algebra_py"` skips; every other import failure propagates
   (exit 1, measured).
3. README bullet "Constant and annihilator arcs are infinite" included the two nonzero pairs (codex, sloppy).
   Fixed in 430a5e4fc: "At the zero pairs, ...".
4. The brief's claim 4 read the binding as finite-precision (codex, sloppy). The production path passes exact
   series; the module docstring and README now say so and name the precision-2 mutant as the censoring case
   (430a5e4fc). The brief's wording, not the record, carried the defect.
5. Conjectures C1 (every one-sided coordinate tangent at all 5040 pairs has jump 1) and C2 (the derivation-flow
   jump is 4 or infinite): hypotheses, not filed; recorded here with the reviewer's falsifiers.
6. Bilinearity plus the exhaustive basis-table check implies coefficientwise agreement for every polynomial arc
   (codex, proved). No change; the 823-arc layer tests the series conversion and valuation code paths.

## Hosted Codex round and its parallel.py fix

The hosted Codex review raised one P1 thread. It found a CPU-bound construction loop over independent items that ran serially, against the parallel.py rule of AGENTS.md. The point arc families now build in a pool map, one item per point, and the derivation flows at p map from the parent process.

Local review of the fix: `codex` on gpt-daybreak-blue-latest at low effort, with MCP servers off, and agy on gemini-4-neon-low as red team. Both read one brief, read-only, and `git status` was clean after the runs. Both found the same defect in PR 1071. The nested `ordered_map` inside a pool worker ran serially, because `parallel.py` gives each worker one slot. The fix maps the 21 derivation flows from the parent process. agy also named the three-item serial loop in `off_sheet_section` of PR 1072, which now maps through the pool too. Both reviewers judged the shared `vb` list in each item not worth changing, because pickle memoizes it once per chunk. Neither reviewer found any other defect.

Validation on the compute workstation (iqm-pin interpreter; PR 1071 used the binding built from gororoba-open 86af6ba6d):
- `--out` gave a record that differs from its predecessor only in `script_sha256`.
- `--self-test` rejected 3 of 3 mutants.
- `--check` found the bytes equal.
- ruff format, ruff check and mypy were clean.

Before the push, `--check` and `--self-test` ran on the committed heads, checked out clean on the workstation with no `--out`. Both records gave bytes equal with exit 0, and the self-tests rejected 3 of 3 mutants.

The Advisor reviewed last. It found that the first verification ran `--check` only after `--out`, so the check compared bytes the same run had just written. The clean check-only run above answers that finding. The brief lives in the session's ignored `docs/local/briefs/2026-11-29-parallel-threads/`, and its text is quoted in the findings above.
