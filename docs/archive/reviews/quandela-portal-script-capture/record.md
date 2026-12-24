# Review record: no script reads the script files of the Quandela portal

Tier T3 (a submission module). Pull request 1415, readers on 2026-12-24.

## agy on gemini-4-neon-high, a2689f772

| Finding | Disposition |
|---|---|
| the README gives the new date of the cloud terms without a source, and its table states the terms of 2022 in the present tense | Fixed in 6881e09bf: the page, its date and the day it was read are named, and the table is marked as that of 2022 |
| a replay of the API inventory writes a missing derived inventory and passes | Fixed in 6881e09bf, with a test |
| a replay ignores an unlisted file in the directory and extra top-level keys of a ledger | Boundary, as before this change: the replay binds the files it names |
| the `month` line of `qd_platform.py` omits the seconds used | Fixed in 6881e09bf |

The run exits 5 because another session created a worktree meanwhile; the state file lists that alone.

Tried without success: a remaining reader of a portal script file; a mutation of a retained file that passes now and failed before; an altered route map or schema of the historical capture; a case where the seconds used and left do not add up to 600.

## opencode-go/deepseek-v4.1-flash, 6881e09bf

| Finding | Disposition |
|---|---|
| when the reference report precedes the month, jobs of the old month after it count as used, so `used` can exceed the balance page's figure | Fixed: the docstring and the runbook state that `used` is an upper bound and `left` a lower one on that reference. The count stays, since the job token cannot tell the two months apart and the other choice could admit a job that does not fit |

Tried without success: the four removed flags, a mutation matrix over every retained kind, a fresh capture with stubbed requests, the dates and counts of the manifests.

## The Advisor, d138d7721

| Point | Disposition |
|---|---|
| the README names a public address as the source of the new date, which was read in the signed-in portal | Fixed: the sentence states where it was read and that no copy is retained |
| `--legal` also fetched two plain pages of www.quandela.com, which the article does not touch | Kept out, and named in the pull request body: the pages are opened in the browser like the rest |
