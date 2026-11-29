# Review: a5 evidence inputs from the workspace checkout (PR #1061)

Scope after the owner's split of 2026-11-29: `distribute/make_kernel.py` and the two rank-locus probes; the six
`build/arc/*.sing` path fixes land in #1064, which reads tracked copies of their inputs by relative path.

## Reviewers

The owner chose the Advisor before the hosted Codex round, and later an opencode free red team for direction.

## Findings and dispositions

1. Advisor: lint-scope claim unverified. Checked: the probes sit outside `code_dirs` and `checked_files` in
   `ci/pr_checks.sh`, and the `lint` check passes.
2. Advisor: probe import path unproven by `py_compile`. Checked: the new `sys.path` line imports
   `rank_locus_padic_lift`; `ROOT` names only `scripts`.
3. Advisor: red `tests (scripts)` and `arm` legs. The same `test_ascella_transition_ci_check.py` cases fail on main
   `fc1a3ff`; filed as #1062 and fixed by #1066.
4. Codex: the record lacked an index row. Fixed in 5d8a0c820.
5. Red team (opencode-go/hy4-flash-free; opencode/deepseek-v4.1-flash-free and opencode/nemotron-3.5-super-vl-free
   refused with the free-usage limit, per `attempts.tsv`): `distribute/make_kernel.py` still named the retired paths
   (fixed), and `build/logs/part-b/vb-manifest.json` is a run record that had been rewritten (restored to its
   recorded bytes).
6. Advisor: none of the edited files' pre-edit sha256 digests appears in gororoba-quantum, gororoba-open, gororoba-math
   or gororoba-infrastructure (checked for `make_kernel.py` and both probes).
