# Review record: per-bin arrays behind the GLS tables

Subject: `docs/evidence/tess-tglc-star-model/gls-bins/` (PR 1536), tier T3. Four claims went to each reader: the tables follow from
the arrays, the manifest maps each file, the README says no more than the code, and the track tables have no duplicate.

| Reader | Commit | Findings | Verdict |
|---|---|---|---|
| `agy`, Neon high | 85e647b39 | 6 | fix first |
| Advisor | e3165029c and its merge of main | 3 | hold until resolved |
| opencode `iceman-contributor-free` | the head that gates the replay | 5 | fix first |
| Codex, hosted round | 6c84f8e6c | 1 | one finding |

| Finding | Disposition |
|---|---|
| agy 1: a cut or swapped table passes | Fixed: the runs of each table are listed in the script; both are self-test cases |
| agy 2: ten of 28 files feed no table | Fixed: flux, window, Walsh and track tables added; an unread file fails |
| agy 3, 6: README names the wrong score pages, and shortens the gap rule and the lag window | Fixed: one row for each kind of run |
| agy 4: scale, bin order, offset order and `time` unchecked | Fixed for the first three by the track tables; `time` is held to digest, length and order, and the README says so |
| agy 5: a doubled source name or an unlisted file passes | Fixed, with cases |
| Advisor: the script is outside the lint and type lists and no gate runs it | Fixed: `ci/pr_checks.sh`, gate `core-tess-gls-bins` |
| Advisor: the edited study README may be pinned | Checked: its former sha256 stands in no tracked file of this repository or gororoba-open |
| opencode: a changed source name of a track table passes | Fixed, with a case |
| opencode: an infinite value in a masked bin passes | Fixed, with a case; variances of finite bins must be positive |
| opencode: a malformed manifest line ends in a traceback | Fixed: reported as a failure |
| opencode: run settings in the README are not replayed | Fixed: the README says that they come from the result pages |
| opencode: the self-test is no proof of completeness | Accepted: it lists its cases and claims no more |
| Codex: the self-test runs its cases in a serial loop | Fixed: cases and track tables run through `parallel.ordered_map` |
