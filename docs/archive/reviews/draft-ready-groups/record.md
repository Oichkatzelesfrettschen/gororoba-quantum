# Review record: draft and ready runs in separate concurrency groups

Tier T3 (a path under `.github/`).

## Observation

On pull request 1391 a push and `gh pr ready` came seconds apart. The ready run 51280110773 was cancelled after 12 s by the
draft run 51280112989, which started in the same second. Both held the group `pr-1391`. The required names ended
cancelled until a rerun.

## Prediction, committed before the trials

The trials use a test pull request whose base is this branch, so its runs read this `pr.yml`. Each trial pushes a commit to
the draft and runs `gh pr ready` at once.

1. In three of three trials the ready run completes, and its six required names report success. No draft run is cancelled by a
   ready run either, since the two hold different groups.
2. A second push to the ready pull request cancels the older ready run, as before.
3. A second push to a draft cancels the older draft run, as before.

Against the change: a ready run that ends cancelled without a newer ready run, a push that leaves two ready runs of one
pull request running, or a trial in which only one run starts and the overlap is therefore untested.

## Result of the trials

Test pull request 1422, 2026-12-24. Prediction 1 is not met: in three of three trials the pushed commit got a draft run
(51666343790, 51672024835, 51677590965) and no ready run. `gh pr ready` came 2 s after each push. The overlap stayed
untested. The missing run is no cancellation, since a cancelled run stays in the list. Prediction 2 holds: ready run
51682923602 was cancelled by the next push while ready. Prediction 3 holds: draft run 51666283282 was cancelled by the
next push while a draft.

## Second prediction, committed before the sweep

Hypothesis: GitHub starts no run for a `ready_for_review` event that comes within a few seconds of a push, whatever the group.
The sweep waits 0, 5, 10 or 20 s between the push and `gh pr ready`, twice each, on the test pull request and on a
control pull request into main, which reads the shared group. Runs are listed 30 s later and then cancelled.

1. At 0 s neither pull request gets a ready run in most trials. A ready run on the control alone would put the loss on this
   change.
2. Wherever both runs start, the control shows one of them cancelled, and the test pull request shows neither cancelled.
   One cancelled run on the test pull request refutes the change.
