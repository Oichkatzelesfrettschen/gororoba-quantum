# Coarse pull-request counterpart of the Cataldo bracket count (PR 1181): local review

The owner's standing reviewers ran on one brief at head b0bf7a191, read-only, without running Python: codex on
`gpt-daybreak-blue-latest` at medium effort, and agy on `gemini-4-neon-medium` as red team. Both found the
counterpart sound: it checks the same two rectangles with the same three conditions, and `bracket_count` returns a
count only when the 20- and 40-point samplings agree. The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| `pr/lint` failed on I001: the inserted constant left two blank lines after the imports; the body wrongly called the finding pre-existing | agy | fixed: one blank line; ruff check, ruff format and mypy pass on the file |
| The body used past tense, omitted exact commands, and counted 1440 solves where the closed perimeter gives 1444 | codex, agy | fixed in the body |
| The failure message read "counts 1, not 1" when only the phase-step condition failed | agy | fixed: the message names both conditions |
| The coarse phase steps may sit close to the 1 rad limit | agy | measured on the compute workstation: largest step 0.326 rad (shift 0) and 0.255 rad (shift 0.3), a threefold margin |
| Both samplings share one grid structure and could miss a narrow phase excursion together | codex | boundary: the audit test keeps the 60/120-point sampling, and the coarse test guards the pull-request budget only |
| Checks ran before the final reformat; pre-commit, the link check and per-call durations were unshown | Advisor | fixed: at d0d709395 ruff, mypy, pytest (calls 13.52 s audit, 1.99 s and 1.81 s coarse), the link check and pre-commit pass on the compute workstation |

## Stand-in counterpart (follow-up pull request)

Heads: f988297de (first commit), 30edd924a (the disagreement row) and their successors on the same branch; each
measured row below names the state it read.

The hosted `tests (scripts)` job of workflow run 49036235937 listed
`test_coarse_bracket_counts_the_pair_and_rejects_an_empty_rectangle[0.0-1]` at 24.38 s, against the 28.5 s failure
line (1.5 times the 19.0 s per-call budget). The calls of 1.99 s and 1.81 s above were warm. Under
`pytest -n auto --dist loadgroup` each row can land on a cold worker, so each pays the first `stiff:10` closure build.

A timing split on four pinned workstation CPUs (sympy 1.14.0, x86-64) tested this prediction, recorded before it ran:

> Prediction recorded 2026-12-13T02:48:49.332Z before profiling test_coarse_bracket_counts_the_pair_and_rejects_an_empty_rectangle (main c6406ea0a), exploratory split.
>
> Inputs: workstation pinned env ci-py3.14.7, 4 pinned CPUs, threads 1, cold interpreter.
>
> Q1: the cold case cost splits into the generic reduction (about 3.8 s), the stiff:10 closure lambdas (under 1 s), _Shooting construction at l_out = 200, and two matching sweeps over 81 and 161 perimeter points; the matching sweeps take over half of the cold cost.
>
> Q2: the warm case (the second parametrize row on the same worker) costs the construction plus the sweeps, without the reduction.
>
> Against: a split where construction or the reduction dominates, or a warm case within 20 percent of the cold one.

Q1 failed, and the deviation names the mechanism. A cold row's pytest call reads 5.05 s. A standalone split of the
same work reads 5.73 s:
- the generic reduction (`cws.generic_reduction`, in the digest-pinned producer) takes 4.35 s;
- the `stiff:10` lambdas take 0.46 s;
- the `l_out = 200` construction takes 0.44 s;
- each matching sweep takes 0.24 s.

Q2 held: a warm row takes 0.87 s.

Mechanism:

- The coarse test carries `pytest.mark.audit` beside the 60-point audit test; gate core-615 runs both.
- `test_bracket_count_winds_once_per_enclosed_zero` runs `bracket_count` on the same rectangles and sampling about a
  stand-in matching function with known zeros: a simple zero inside, the same zero outside, a double zero inside,
  a zero 1e-9 inside the lower side between perimeter samples, where the phase turns by about pi in one step and
  the guard must reject the sampling, and a stand-in whose zero the coarse sampling alone encloses, where the count
  must read `None`.

Prediction for the branch, recorded before its run:

> Prediction recorded 2026-12-13T02:51:22.057Z before the branch run (main c6406ea0a).
>
> Q1 outcome (exploratory profile, recorded earlier): refuted; the generic reduction takes 4.35 s of 5.05 s per cold case, the sweeps 0.24 s each.
>
> F1: test_bracket_count_winds_once_per_enclosed_zero takes under 0.1 s per row cold on 4 workstation CPUs; rows give 1, 0 and 2 with every phase step under 1.
>
> F2: it fails on the mutants "phase[0] - phase[-1]" (orientation) and "int(...)" in place of "int(round(...))" (truncation of a winding read slightly under an integer); the second may pass if the stand-in winding reads at or above the integer, which is itself recorded.
>
> F3: the unmarked continuation file runs under 1.5 s cold; hosted, no continuation test reaches the 25-entry listing.
>
> Against: a row over 0.1 s, the orientation mutant passing, or a hosted continuation entry in the listing.

Measured on four pinned workstation CPUs:

| Check | Result |
|---|---|
| at b40987333: `sh ci/pr_checks.sh tests` on the file | exit 0, 7 passed in 2.87 s |
| at b40987333: the whole file in one process with no marker filter | 14 passed in 124.57 s |
| unmarked continuation file, `-n 4 --dist loadgroup`, cold runs | 6 passed in 0.81 s and 0.85 s before the disagreement row, 7 passed in 0.83 s and 1.41 s after it; 4 passed in 6.02 s at c6406ea0a before the change |
| each counterpart row | 0.01 s or less |
| `-m audit` before the edge row | 7 passed in 108.81 s |
| whole file in one process with no marker filter, before the edge row | 12 passed |
| mutant: orientation `phase[0] - phase[-1]` | fails the two rows that wind |
| mutant: the agreement rule inverted | fails four rows |
| mutant: the coarse count returned whatever the finer sampling reads | fails the `samplings-disagree` row |
| mutant: phase-step guard reading 0 | fails the edge row |
| the mutant rows above | read at 30edd924a, whose `bracket_count` and counterpart rows equal b40987333's |
| mutant: `int(...)` truncation in place of `int(round(...))` | passes: the stand-in windings read at or above their integers, as F2 allowed |

Hosted, workflow run 49061438591 at 035101f79: no continuation test reaches the 25-entry duration listing of either
scripts job (x64 floor 6.97 s, from 24.38 s and 22.71 s; macOS arm floor 5.02 s), so F3 held. In that run no x64 entry
reaches 19 s: the two entries over 19 s in run 49036235937 (`test_cataldo_threshold_hypotheses` 21.42 s,
`test_search_growth_times_small_grid[1-slope-0.846]` 20.62 s) fall below the 6.97 s floor, a spread that tracks cold
placement on the xdist workers. The macOS arm listing reads `test_algebra_device_conjectures` at 26.48 s and 20.92 s.

The real `stiff:10` problem leaves the pull-request lanes. Its two rectangles run in the two audit tests. The
retained continuation record reproduced byte for byte in the 2026-12-08 recompute receipt of
`docs/state/plans/casimir-like-wormholes.json`, which took 9474 s; no gate recomputes it.

The plan's receipts name the test file's digests at revisions 7dcc38429 and 5634212b0, and `AGENTS.md` ("Documents")
refreshes a binding digest in the change that alters what it binds. This change adds a receipt to the
`stiffness-continuation` step of `docs/state/plans/casimir-like-wormholes.json` at b40987333, naming the new test digest
beside the unchanged producer and record; `scripts/plan_tracker.py check` enforces that receipt's freshness.

| Reader | Finding | Disposition |
|---|---|---|
| `agy` (Neon medium) | not run (unavailable) | the owner's Neon-out ladder: `agy` on claude-sonnet-5-5-high and `opencode` on muse-ember |
| `codex` (medium) | claims 1 to 4 hold | holds |
| `codex` | claim 5: the listed cold components sum to 5.73 s against the stated 5.05 s | survives; fixed: the pytest call and the standalone split are named apart |
| `codex` | a count that ignored the agreement rule passed every row | survives; fixed: the `samplings-disagree` row requires `None` |
| `codex` | the record claimed a gate that recomputes the continuation record | survives; fixed: the 2026-12-08 recompute receipt is cited, and no gate recomputes it |
| `agy` sonnet-high, muse-ember (head 30edd924a) | claims 1 to 4 hold | holds |
| `agy` sonnet-high | the hosted half of F3 has no result yet | survives; the row follows this branch's hosted run |
| `agy` sonnet-high | "about 6 s before the change" had no source | survives; fixed: 4 passed in 6.02 s at c6406ea0a |
| `agy` sonnet-high | the section named no head for its counts | survives; fixed: the heads line |
| `agy` sonnet-high | the edge row leaves its count unread without saying why; a bare string sentinel | survives; fixed: a comment and the `UNREAD` constant |
| muse-ember | the fix prediction block puts 4.35 s "of 5.05 s" | boundary: the block quotes the prediction as recorded and keeps its words; the paragraph above it names the 5.05 s pytest call and the 5.73 s standalone split apart |
| Advisor (head b40987333) | the digest rule of `AGENTS.md` asks for a refreshed binding; "no gate recomputes it" rested on one reader; read the full hosted listing; bring the record and body to the head | fixed: the plan receipt; `ci/gates.json` names no recompute of `continuation.json`; the listing's other entries over 19 s (`test_cataldo_threshold_hypotheses` 21.42 s, `test_search_growth_times_small_grid[1-slope-0.846]` 20.62 s) go to the owner as open items; the rows at b40987333 |
| Codex (head 035101f79) | none | holds |
