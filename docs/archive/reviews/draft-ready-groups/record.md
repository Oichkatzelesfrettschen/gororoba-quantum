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

## Result of the sweep

Pull request 1422 has the split groups, control 1426 the shared group.

| Gap | Split groups | Shared group |
|---|---|---|
| 5, 10 and 20 s, two each | draft and ready runs both alive after 30 s, 6 of 6 | draft run cancelled 5 of 6, still running beside a pending ready run 1 of 6 |
| 0 s, two each | draft run only, 2 of 2 | ready run only, 2 of 2 |

The second prediction holds at 5 s and more on the test pull request. The first is not met: at 0 s the control got a ready
run and the test pull request did not, which this record names as evidence against the change. The two pull requests also
differ in their base branch.

## Third prediction, committed before the probe

Two pull requests share one base and differ in the group line alone. Their `pr.yml` holds one 100 s job, and `run-name` prints
the event action and the draft state of the payload. Ten trials each wait 0 s, and two each wait 5 s.

1. If the group line causes the loss, the shared arm shows a `ready_for_review` run in most 0 s trials and the split arm in few.
2. If event delivery causes it, both arms lose the `ready_for_review` run about equally often at 0 s. A full run then depends on
   whether the payload of the push already reads `draft: false`.
3. At 5 s the split arm completes both runs, and the shared arm cancels one.

## Result of the probe

Pull requests 1427 (split) and 1428 (shared), one base, 2026-12-24.

- At 0 s the split arm lost the `ready_for_review` run in 10 of 10 trials and the shared arm in 9 of 10. The tenth shared trial
  started it and then cancelled it. The loss comes from event delivery, so prediction 2 holds and prediction 1 is refuted.
- At 5 s, one trial read to its end per arm: the split arm completed the draft and the ready run, and the shared arm cancelled the draft run.

Boundary: a `gh pr ready` within about 2 s of a push can start no full run, with either group. Wait for the draft run to appear
first. A pull request in that state stays blocked, since the required names go unreported.

The first reader (agy) refused on its quota, and the owner asked on 2026-12-24 to resolve the failure and merge, so no reader and no
hosted round ran.
