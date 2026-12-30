# Commit width hook, changed-record check and IQM build environments

Tier T3, pull request 1630. The brief challenges six claims: the width
rule judges messages as git writes them; `changed BASE` names each
newly unbound float record; it runs in a blob-filtered checkout of
`ci/`; it would have caught the records of 2026-12-28 and 2026-12-29;
`docs/PYTHON.md` states where the IQM cases rebuild; and the hook
settings change no existing hook.

## First reader

Gemini Neon high read `08ad12379`. The dispositions refer to
`0213cae1d`.

| Finding | Disposition |
|---|---|
| The document said IQM case bytes build in the runner image and nowhere else; four gated cases fail there, and one of them passes on the host | Accepted. Six `check` commands ran on the host and in the image. The document lists the outcomes; two Grover cases rebuild in neither and have an open work item. |
| One fetch per changed record in a clone without blobs; a rebind of the ledger takes 636 | Fixed. One fetch reads all; a test counts it. |
| An exemption with a blank reason and a bound record no gate declares pass | Fixed, with a test. |
| A symbolic link among the records ends in a decoding error | Fixed. It is named as a finding. |
| An address excuses all prose on its line; trailer keys in title case and other schemes fail | Fixed. The address counts as no column. |
| A comment prefix with a space hides the scissors line | Fixed. |
| A subject that opens with "Merge " skips the body, and a `#` line of `-m` passes | Accepted as boundaries, stated in the docstring. |
| A trailing slash in `replays`, an emptied directory and a base without the ledger fail | No change. Each fails closed, and main holds none of them. |
| The hook settings narrow three hooks from every stage to pre-commit | Intended. Without it they would run on the commit message; no document installs another stage. |

## Second readers

DeepSeek V4.1 Flash high (paid) and Mistral 5 Flash max read
`0213cae1d` separately. The dispositions refer to `170c655f0`.

| Finding | Reader | Disposition |
|---|---|---|
| A path such as `results/abc-def` sorts before the files of `results/abc`, so a valid exemption of the latter fails | Mistral | Fixed. The file test left; the nightly check has none. A test holds the case. |
| Trailer keys in lower case, without a space or with the key Bug fail | both | Fixed. |
| Any other trailer key fails | DeepSeek | No change. An open key list would excuse prose such as "Note: ...". |
| The docstring claims all findings of `problems` | DeepSeek | Fixed. It names the digest comparison and leaves image and arithmetic to the nightly check. |
| A submodule entry among the records ends in an error | both | No change. It fails closed, and the repository holds none. |

DeepSeek replayed 55 merges of the two days: 15 records in five pull
requests, none in the other 50. The commit message of `b7059ea97`
counts the 14 merges that touch the manifest or the ledger.

## Further reader

DeepSeek V4.1 Flash high, the model of a second reader, read `4087b0d28`
again and opened the code behind each row above. Each disposition holds.

| Finding | Disposition |
|---|---|
| The hook refuses the message git writes for `merge --squash`, whose subjects stand behind four spaces | Fixed, with a case. |
| The base manifest and ledger take a fetch each beside the batch | No change. The number is constant: three fetches at most. |

Over the last 20 merges of main, 19 pass the check and one names an
unbound float record.

## Advisor

The Advisor read the diff of `ci/runner_image_records.py`, the hook, the
workflow step and the documents on 2026-12-30, last of the local
readers, and ruled that every row above holds.
