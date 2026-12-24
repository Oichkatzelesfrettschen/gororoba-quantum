# Review record: macOS jobs behind a repository variable

Pull request 1429. Tier T3, printed by the workspace tier script on a path under `.github/`. On 2026-12-24 the owner asked
to disable the macOS runners in every workspace repository. `pr.yml` of this repository is the one workflow there that
names a macOS runner on a default branch.

## Prediction, committed before the ready run

`MACOS_RUNNERS_ENABLED` is unset. When the pull request turns ready:

1. `arm-macos-shard` and `arm-macos` end as skipped, and no job of the run asks for a `macos-26` runner.
2. `lint`, `types`, `tests`, `contracts` and `arm (ubuntu-26.04-arm)` run and pass.
3. The run ends without the 21-minute wait for a macOS runner.

Against the change: a macOS job that is queued, or a required check that is skipped or absent.

With the variable at `true` the two conditions reduce to the earlier ones. That is read from the code; the outage leaves no
runner to test it on.

## Readers

| Reader | Model | Head | Outcome |
|---|---|---|---|
| agy, first seat | gemini-4-neon-high | none | not run: 0 percent of the weekly quota |
| opencode, first seat | opencode-go/iceman-contributor-free | 448878543 | finding M1 |
| opencode, `auto-t3` | opencode-go/deepseek-v4.1-flash | none | refused at the 79 percent ceiling of the weekly window; the route fell to iceman-contributor-free, the same model as the first seat, with the same finding |
| opencode, second model | opencode-go/beam-contributor#high | 9de75be21 | all four claims hold |
| Advisor | the advisor tool | 9de75be21 | the change holds; M2 and M3 |

| Id | Finding | Disposition |
|---|---|---|
| M1 | Three live texts still counted six required checks | Fixed in 9de75be21 |
| M2 | The search for such texts had read Markdown alone | Rerun over JSON, YAML, TOML, Python, shell and TSV outside the archive, the evidence and the results: no further text counts them |
| M3 | The skip was untested | The prediction above; the result goes into the pull request |

## Turning the jobs back on

1. `gh variable set MACOS_RUNNERS_ENABLED --body true`.
2. Then add `arm (macos-26)` to the required checks of main. In the other order every pull request is blocked, since a
   skipped job reports under its unevaluated name.
3. Return the six texts that name five checks: `AGENTS.md`, `ci/layout-and-gates.md`, `.github/copilot-instructions.md`,
   `docs/runbooks/codex-review-loop.md`, `docs/design/operating-rules-contract.md` and
   `docs/notes/topics/gurvits-computational-boundaries.md`.
