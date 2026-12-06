# Review reconciliation: seed-scan rule in ci/AGENTS.md and fail-closed rebinding (pull request 1183)

The brief is [brief.md](brief.md). Both reviewers read the first head, which changed only the ci/AGENTS.md paragraph:
- codex on gpt-daybreak-blue-latest at medium effort (code review);
- agy on gemini-4-neon-medium (red team);
- then the Advisor.

| Finding | Source | Disposition |
|---|---|---|
| The text omits the `reversed` and `sorted` wrappers the scan unwraps | codex 2, agy 1.4 | Fixed: the paragraph names `tuple`, `list`, `reversed` and `sorted` without keywords. |
| `zip(..., strict=True)`, a zip with a non-range argument and a list target are skipped | codex 1, agy 1.2 | Fixed in the text: only a keyword-free `zip` whose every argument is a resolvable range counts. A list target stays outside, as the text now implies by naming the forms. |
| A constant row covers only a unit-step `range(start, NAME)` with the constant as its stop, lives only in reproduction_seeds.json, and carries exact-field, start-below-stop, count and uniqueness rules | codex 3, 4, agy 1.1, 2.1 | Fixed in the text: each rule is stated, and a stepped range keeps one row per value. |
| A bound rebound inside a function, in both branches of an `if`, or by a `match` capture escapes the refusal, and an attribute loop target skips it | agy 1.3 | Fixed in code: `rebound_integers` walks every scope, `binding_counts` reads `MatchAs`, `MatchStar` and `MatchMapping` captures, and the loop refusal reads attribute targets as `target_ranges` does. A parametrized test covers the four shapes. |
| A module constant shadowed by an unrelated parameter fails the scan | agy 1.3 | Boundary: intended. A name with more than one binding has no single value for the literal scan; the text says so. |
| A rebound bound beside a computed argument, as in `range(0 + 1, N)`, stays outside the scan | agy 1.3 | Boundary: a range with a computed argument is a run-time bound, the form live_run's `range(SEED_TRANSPILER, SEED_TRANSPILER + seeds)` takes. |
| Multi-iterable `map` overcounts; `obj.map` matches; vararg seed parameters and keyword iterables are skipped | agy 1.5 (nit) | Boundary: the text limits `map` to the second positional argument. The multi-iterable overcount and the `.map` attribute match are left to issue 1115. |
| Allocation, reserved and owned row rules, duplicate-row and shrink exceptions, seed-name suffixes, `PLAIN_SEED_FLAGS` and `resubmissions` are not in the paragraph | agy 2.2–2.4 | Boundary: these rules predate the change and are outside the range-loop rule this paragraph replaces. |

## Validation

On the compute workstation at 3152534dd:
- `sh ci/pr_checks.sh lint` and `types`: exit 0.
- `ci/seed_provenance.py --check`: 1,302 seed literals accounted.
- `tests/ci/test_seed_provenance.py`: 66 passed and 2 failed. Both failures are `test_code_seeds_are_accounted` shards that exceeded the 15 s call budget at load average 35. Different shards failed on each rerun ([3], [6], then [5] and [7]).
- Timing comparison: `--check` took 13.9 s and 12.5 s on the branch against 11.5 s and 13.2 s on main, run in alternation under the same load. Hosted CI decides the budget.
