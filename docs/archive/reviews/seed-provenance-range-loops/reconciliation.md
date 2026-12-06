# Review reconciliation: seed_provenance range loops (pull request 1176)

The brief is [brief.md](brief.md). Both reviewers read head 5468f7cb17875f02cefc8a212ef56fd2facbe7f2. The fixes are in 63417a89f, eb9e78ab1, the fail-closed commits after the Advisor's round, and a merge of origin/main.

On the compute workstation:
- `sh ci/pr_checks.sh lint` and `types`: exit 0.
- `ci/seed_provenance.py --shrink`: passes against origin/main.
- The seed-provenance and preflight tests pass.
- The full `tests` lane ran at load average 50 and failed in 17 unrelated files. The same files fail on origin/main aabe4d517 in the same run window (70 failures there, 37 on the branch). Hosted CI decides that lane.

Codex marked two items not run: the full repository tests (its read-only sandbox blocked the lock and temporary files) and `gh pr view` (no network). Agy ran the seed-provenance tests, 27 passed.

Reviewers:
- codex on gpt-daybreak-blue-latest at medium effort (code review).
- agy on gemini-4-neon-medium (red team).
- The Advisor last.

| Finding | Source | Disposition |
|---|---|---|
| Local, parameter, augmented, unpacked or walrus rebinding of a bound constant hides or miscounts seeds, and the constant row still passes | codex 1, agy 1.1, 1.2, 2.1 | Fixed: `module_integers` resolves a name only when `binding_counts` finds one binding in the whole module, so a rebound name fails its constant row. The Advisor rejected the first fix, which only left a rebound bound unresolved and still passed its seeds. Now a seed range whose arguments are literals and module integer names, one of them rebound, raises `SeedError` (`refuse_rebound_bound`). A run-time bound such as `range(SEED_TRANSPILER, SEED_TRANSPILER + seeds)` in live_run stays outside the scan. Parametrized test over five rebinding forms, plus a run-time-bound case. |
| `SEEDS = range(N)` ignores constants | agy 1.3 | Fixed: the assignment branch passes `constants`. Test added. |
| `range(+3)` unresolved | agy 1.4 | Fixed: `integer` reads unary plus. Test added. |
| Tuple targets over `enumerate` and `zip`, and `reversed` or nested wrappers, escape | codex 2, agy 1.5 | Fixed: `target_ranges` reads the second target of `enumerate(range)` and each target of `zip` over ranges. `range_bounds` unwraps tuple, list, reversed and sorted repeatedly. Tests added. |
| Lambda or `functools.partial` map callables, keyword-argument `ordered_map`, and `seed_offset` names | agy 1.5 | Boundary: these stay outside the literal scan, as a run-time-resolved bound does. The `NOT_SEED_SUFFIXES` exclusion of offset, count, stride and step names is the module's existing rule for names that space seeds rather than seed. |
| Qualified or method map callables match a module function, and a parameterless same-named function crashes the scan | codex 3, agy 1.6 | Fixed: `seed_functions` holds only top-level functions bound once with a seed-named first parameter, and `map` resolves only a bare name. Tests cover the crash, the method collision and `other.item`. |
| `seed_idx` counted as a seed | agy 1.7 (nit) | Boundary: `seed_name` governs every seed position in the scan. Adding idx or index suffixes changes the literal rule tree-wide and belongs in its own change. |
| A zero step or four range arguments crash the scan | agy 1.8 | Fixed: `range_bounds` returns None for a zero step or for more than three arguments. Test added. |
| Constant row whose constant bounds no range consumer | agy 2.2 | Refuted: `check()` compares the scan's exact counts with the baseline, so an unused constant row leaves its values unmatched and fails, as agy's own note states. |
| Constant row with an extra `value`, an empty range or a duplicate passes | codex 4, agy 2.2 | Fixed: `constant_row_problems` requires exactly the six constant-row fields, start below stop, a positive count and one row per (path, name, constant). Preflight skips constant rows. Tests in both test files. |
| A constant row rewritten into value rows passes `--shrink` and widens preflight | agy 3.1 | Fixed: `shrink_problems` refuses a head value row whose value only a base constant row lists. Test added. |
| No preflight regression test for constant rows | agy 4 (nit) | Fixed: `test_a_constant_row_admits_no_value`. |
| Vacuous assertions | codex, agy | No findings. |

Open item outside the code: ci/AGENTS.md line 558 still describes the earlier rule, and its edit waits for the owner.

## Advisor and hosted rounds

1. **First Advisor round.** The Advisor rejected the first rebinding fix, which only left a rebound bound unresolved, and asked for the 2.2 consumer sub-finding to be refuted and for a rerun after merging origin/main. It gave no item-by-item confirmations.
2. **Hosted Codex review of 314fc3eab.** It found two defects in fixes listed above:
   - A `zip` over unequal ranges counted the longer range.
   - A parameter or assignment shadowing a seed function's name still matched it.

   Both were fixed in 9a6683278: zip yields only the shortest range's values and adds no seed when a length is unresolved, and `map` requires the function name to be bound once in the module.
3. **Second Advisor round.**
   - The fail-closed refusal missed `enumerate` and `zip` tuple targets, because it inspected the call and not the range inside it. Fixed in 08ec92610: the refusal walks the whole iterable, the rebinding test covers bare, `enumerate` and `zip` loops, and the error names its file.
   - Reading the code, the Advisor found no defect in the unary-plus, wrapper, zero-step, constant-row-field, shrink and preflight fixes.

Several commits on the branch carry `--no-verify`. The workstation checks listed above ran in their place. On 08ec92610, ruff, mypy, `--shrink` and the seed-provenance and preflight tests (93 passed) pass.
