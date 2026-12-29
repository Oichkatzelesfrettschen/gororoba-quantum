# Core shard step limit

The T3 brief challenges five claims about the step limit of the core
shard in `full.yml`. The scheduled run of 2026-12-29 ended the shard at
its 8-minute limit while it ran slowly and did not hang. The run time
follows the runner. The change raises the step limit to 12 minutes and
the job limit to 16 and changes nothing else. The comment states
measured values. A higher limit, and not a third shard, is the repair.

## First independent pass

Gemini Helium medium reads 7d8728841, one tier step below the reader the
tier names. Its worktree remains clean. It confirms the linear progress
(largest gap between two progress lines 50.4 s), the three runner
profiles, the 129 to 151 s that the steps before pytest take, and that
no test or document pins the former limits. The dispositions refer to
55fb175aa.

| Finding | Disposition and evidence |
|---|---|
| F1, the comment calls all three runs scheduled; the 219 s run was dispatched by hand | Fixed. The comment reads "runs of 2026-12-28 and 2026-12-29". |
| F2, the speed factor has a floor of 1.0, so the factors understate the spread: the EPYC 7763 run took 2.3 to 2.4 times the EPYC 9V45 run | Fixed. The comment names the calibrations 0.49, 0.80 and 1.04 s, and states 467 s as time after the workers started. |
| F3, the evidence that decides between a limit and a third shard is a completed report on the slowest model | Recorded. `docs/runbooks/ci-runtime.md` names a core shard near 10 minutes on that model as the point to split. |

## Second independent pass

DeepSeek V4.1 Flash high reads 55fb175aa and confirms claims 1 to 4.
It reads the artifact of the first attempt of the scheduled run of
2026-12-28: EPYC 7763, 454.6 s. The disposition refers to the final
head.

| Finding | Disposition and evidence |
|---|---|
| S1, the runbook gives 6952 tests as the size of the shard; that is the count of the run that timed out, and the head collects 7002 | Fixed. The sentence names the run. |

## Advisor ruling

No separate Advisor call rules on this change, and no outside reader
reads the last wording fix before the hosted round.

## Validation

- `actionlint .github/workflows/full.yml`: no output.
- `ci/check_us_spelling.py origin/main`: pass.
- The limit itself is first exercised by the next scheduled run; no
  test runs a workflow.
