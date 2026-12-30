# Review of the vendored tglc star model

The change vendors the tglc 0.8.1 routines the TESS moving-object pilot calls into `gororoba_quantum/tess/`, with the
equivalence harness `scripts/tess_tglc_equivalence.py` and
[the evidence record](../../../evidence/tess-tglc-star-model/README.md) (pull request 1233).

## Reviewers

- Seven passes of the standing pair at high effort: `codex` (gpt-6.2-sol) as reviewer and `agy` (gemini-4-neon-high)
  as adversarial reviewer, each on one brief per pass. Findings of high consequence fell from 3 to 2, 1 and 0 over
  passes 4 to 7; pass 7 found no code defect. Several `agy` runs exited 5 because another process changed the
  shared repository configuration during the run; the reviewed tree stayed clean each time, so those reports stand.
- The owner declined further readers.
- The Advisor read the change at 1dd8dd876. Its findings: the evidence record carried a sentence the table
  contradicts, estimates credited to a review pass, and two citations copied from a report; these are corrected in
  8d643c7e3. It also asked that the rank cutoff, a change from stock behavior, be settled before the hosted round.
- The owner asked for an adversarial red team of the cutoff and the setup on `agy` (gemini-4-carbon-low), with web
  research on practice, and for its findings to be implemented after an Advisor review. The Advisor read the report
  and required two measurements, with a decision rule recorded before either ran. Both held, and the cutoff became
  `max(m, n) * eps` of the solve precision (84123d26f, e85eadca3). The section "Carbon red team" of
  [the reconciliation](reconciliation.md) gives each finding's disposition.

## Evidence class of the dispositions

- Measured: the NumPy 1 casting rule (sections "Correction of P3a and R2" and "Parent check at 007e3cdac", which reverse
  dispositions first settled by a source read), the kernel-dependent rank (V1), and the rank cutoff on both sides
  (`rank_cutoff_measure.py` and its two outputs in the evidence directory).
- Source read: every other disposition.
- The fail-before counts of the regression tests are as the implementing agents reported them; the parent did not
  rerun the tests on the pre-fix trees.

## Commits no local reviewer read in full

1dd8dd876 (docstring wording), 8d643c7e3 (evidence-record corrections; the red team read that head for the cutoff and
the setup), and 84123d26f, e85eadca3 and the commit that adds this record (the cutoff change, its test, the measurement script, its QRNG seed allocations and its outputs), and d3c51c77a with the record commits after it (the parallel reference path that the hosted round asked for; its gate is the only check of it, and no reviewer, local or hosted, read it). The
gate of the final head ran on an x86-64 compute host: ruff format and check, mypy on the touched files, the test file
under the default dispatch, Prescott and Haswell (302 passed each), the seed ledger check (1312 literals accounted),
the candidate archive regenerated with the unchanged sha256 `a5d75fb4...`, and the comparator at exit 0. The hosted Codex round read e1367b8e6.

## Hosted Codex round

One round, requested at e1367b8e6 by `scripts/codex_review_request.sh`, posted one P1 thread: the reference producer of
`scripts/tess_tglc_equivalence.py` fitted its 60 frames in a serial loop, against the repository rule that maps
independent CPU-bound items through `parallel.ordered_map`. Fixed in d3c51c77a: the stock `fit_psf` calls and the
subtraction run through `parallel.ordered_map` with module-level picklable callables, and every numerical call of the
reference stays stock tglc's or the harness's own. Measured on the compute host: the reference archive sha256
`19361548...` is the same under one worker, four workers and the earlier serial run, `compare` passes at a maximum
difference of 0.000e+00, ruff and mypy pass on the file, and the test file passes (302). No further round was requested. Each process that imports tglc prints the ESA Gaia archive notice that astroquery fetches on import: one line in the one-worker run and five in the four-worker run (parent and four workers), so every spawned worker of the reference path contacts the archive once.

## Retained material

[reconciliation.md](reconciliation.md) holds every finding of every pass and its disposition, with worktree paths and
other processes' branch names removed. The briefs and raw reports stay in the private review directory.

[Sector 19 CCD search code review](blind-s19-ccd-code.md) reconciles the Neon-low read of the stage 2 search code and admission.
