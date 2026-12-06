# Review reconciliation: seed_provenance range loops (pull request 1176)

Both reviewers read head 5468f7cb17875f02cefc8a212ef56fd2facbe7f2. The fixes are in 63417a89f and eb9e78ab1. They were checked with ruff, mypy and `sh ci/pr_checks.sh tests tests/ci/test_seed_provenance.py tests/scripts/test_preflight_check.py` (79 passed), and `ci/seed_provenance.py --shrink` passes against origin/main.

Reviewers:
- codex on gpt-daybreak-blue-latest at medium effort (code review).
- agy on gemini-4-neon-medium (red team).
- The Advisor last.

| Finding | Source | Disposition |
|---|---|---|
| Local, parameter, augmented, unpacked or walrus rebinding of a bound constant hides or miscounts seeds, and the constant row still passes | codex 1, agy 1.1, 1.2, 2.1 | Fixed: `module_integers` resolves a name only when `binding_counts` finds one binding in the whole module. A rebound bound is unresolved and its constant row fails. Parametrized test over five rebinding forms. |
| `SEEDS = range(N)` ignores constants | agy 1.3 | Fixed: the assignment branch passes `constants`. Test added. |
| `range(+3)` unresolved | agy 1.4 | Fixed: `integer` reads unary plus. Test added. |
| Tuple targets over `enumerate` and `zip`, and `reversed` or nested wrappers, escape | codex 2, agy 1.5 | Fixed: `target_ranges` reads the second target of `enumerate(range)` and each target of `zip` over ranges. `range_bounds` unwraps tuple, list, reversed and sorted repeatedly. Tests added. |
| Lambda or `functools.partial` map callables, keyword-argument `ordered_map`, and `seed_offset` names | agy 1.5 | Boundary: these stay outside the literal scan, as a run-time-resolved bound does. The `NOT_SEED_SUFFIXES` exclusion of offset, count, stride and step names is the module's existing rule for names that space seeds rather than seed. |
| Qualified or method map callables match a module function, and a parameterless same-named function crashes the scan | codex 3, agy 1.6 | Fixed: `seed_functions` holds only top-level functions bound once with a seed-named first parameter, and `map` resolves only a bare name. Tests cover the crash, the method collision and `other.item`. |
| `seed_idx` counted as a seed | agy 1.7 (nit) | Boundary: `seed_name` governs every seed position in the scan. Adding idx or index suffixes changes the literal rule tree-wide and belongs in its own change. |
| A zero step or four range arguments crash the scan | agy 1.8 | Fixed: `range_bounds` returns None for a zero step or for more than three arguments. Test added. |
| Constant row with an extra `value`, an empty range or a duplicate passes | codex 4, agy 2.2 | Fixed: `constant_row_problems` requires exactly the six constant-row fields, start below stop, a positive count and one row per (path, name, constant). Preflight skips constant rows. Tests in both test files. |
| A constant row rewritten into value rows passes `--shrink` and widens preflight | agy 3.1 | Fixed: `shrink_problems` refuses a head value row whose value only a base constant row lists. Test added. |
| No preflight regression test for constant rows | agy 4 (nit) | Fixed: `test_a_constant_row_admits_no_value`. |
| Vacuous assertions | codex, agy | No findings. |

Open item outside the code: ci/AGENTS.md line 558 still describes the earlier rule, and its edit waits for the owner.
