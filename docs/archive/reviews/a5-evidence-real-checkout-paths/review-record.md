# Review: a5 evidence inputs from the workspace checkout (PR #1061)

Head under review: the first commit of branch `a5-evidence-real-checkout-paths`.

## Reviewers

The owner chose the Advisor (the `advisor` tool) before the hosted Codex round.

## Advisor findings and dispositions

1. Lint-scope claim unverified. Checked: the probes sit outside `code_dirs` and `checked_files` in `ci/pr_checks.sh`, and the `lint` check passes on the head. The PR body now states that.
2. Probe import path unproven by `py_compile`. Checked: the new `sys.path` line imports `rank_locus_padic_lift`; `ROOT` names only `scripts`, so `docs/local` is not needed by the probes.
3. Four edited Singular scripts were not executed. The PR body now lists them as not run; they use the `read()` form measured to work.
4. Red `tests (scripts)` and `arm` legs. The same two `test_ascella_transition_ci_check.py` cases fail on main `fc1a3ff` (run 46198784949); filed as issue #1062.
