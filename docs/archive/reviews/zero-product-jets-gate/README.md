# Review record: on-demand gates for the zero-product jets record (gororoba-quantum PR 1397)

Tier T3 from `workspace/review_tier.py`: a path under `ci/`. The pair read head 68659f228 on one [brief](brief.md);
the fixes landed as 754a8745e. The owner chose no further readers at the T3 offer and a counsel panel as the last
local read; the panel read 754a8745e, and its fix landed as d837219f0. Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-4-neon-low | 68659f228 | report, 1 finding, one conjecture; tree unchanged |
| opencode | opencode-go/subq-savant-1.4-free#high | 68659f228 | report, 2 findings, one conjecture; its session had no shell, so it read files alone; tree unchanged |
| counsel (Claude subagent, Sonnet) | sonnet | 754a8745e | rulings on 12 findings, 2 new points on this pull request |
| counsel (grok, sandboxed) | grok | 754a8745e | rulings on 12 findings, 1 new point on this pull request |

The counsel packet has sha256 0f3b47404579362cf005ba265d21ce9b485de7927a70887209af29e7ea91a764; it carried the
findings of this pull request as F10 to F12 beside nine of a pull request in gororoba-math. A counsel is a different
reviewer from the Advisor, and the Sonnet seat is a weaker model than the acting session.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 2 | the `--check` gate has no `--self-test` gate beside it, unlike its neighbors | Fixed in 754a8745e: gate `core-a5-zero-product-jets-self-test`, 14 s measured, passes through the gate runner; the record's README names both gates |
| 2 | opencode 1 | `seconds: 305.0` is wall time on six workers, and `ci/layout-and-gates.md` ("Gate cost") says to measure a gate's cost in CPU seconds | Boundary: `seconds` is the estimate that `--max-seconds` filters by, and neighboring gates declare wall time (`core-a5-kernel-branching`, 140.0). The field reads 451.0, the gate runner's wall time, and the README gives the CPU seconds of the direct run |
| 3 | opencode 4 | "ten workers" was derivable from `count = min(workers(), len(items))` and ten items, so "the default worker pool" lost information | Fixed in 754a8745e: "at most one worker for each of its ten items"; no retained record states `GOROROBA_WORKERS` of the 4 s run, so the width stays an upper bound |

Both readers confirmed the gate command against the record's README and the script's `main`, the index row
against the kernel-branching record, and that no tracked file of this repository binds the two edited Markdown
files by digest.

## Counsel

Both seats confirmed the three dispositions.

| # | Seat | Finding | Disposition |
|---|---|---|---|
| C1 | Sonnet, grok | the record's README gave "451 s wall and 1,282 s of CPU" as one measurement; the 451 s is the gate runner's run and the CPU time belongs to the direct 305 s run, whose user and system time is 1,287 s | Fixed in d837219f0 |
| C2 | Sonnet | the pull-request body describes the first head: 305 s in `seconds`, the first wording of the timing sentence, no self-test gate | Fixed: the body is rewritten on the final head |

## Conjecture

Both readers list the five other `--check` scripts of `docs/evidence/a5-zero-product-jets/` as ungated, with
`vb_sheet_rank.py` (7 s) the cheapest and `valuation_jump_crosscheck.py` needing a requirement kind the runner
lacks. Each result file pins `zero_product_jets.py` by sha256, so a gate on any of them fails when that script
changes until the record is regenerated. Open; this change gates the one script.

## Hosted round

One Codex round on a0b9489d3: no finding and no thread. All checks of the pull-request workflow passed on
that head.
