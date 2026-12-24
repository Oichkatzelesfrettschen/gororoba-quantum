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
