# On-demand gates that fail on main

Tier T3, pull request 1633. The brief challenges six claims: the edits of
evidence scripts change types or layout alone; the two billing records
rebuild from the runs they list; the matched Tuna-17 check reads the
catalogue its proposal binds; the link check fails on every other broken
link; the lint and type exceptions reach the named files alone; and no
digest-bound file changes.

## First reader

Gemini Neon high read `83efce6a5`. It confirms claims 1, 2 and 5. The
dispositions refer to `e03eb1bda`.

| Finding | Disposition |
|---|---|
| Two changed files are digest-bound: the projector review note by a plan, `gram_tail_bounds.py` by gororoba-math | Fixed. Both have their bytes again; `pyproject.toml` names the type codes of the script. |
| The link exemption passes a link of the two named notes to any other open plan | Fixed. The check takes the rule of `scripts/check_markdown_links.py`: a plan holds the exact bytes of the note. An edit of a link changes those bytes, and one byte more fails the check. |
| The live compiler process reads the live catalogue | Fixed. The entry starts itself in that process. |
| The added catalogue copy equals `matched-zero-divisor-catalogue.json` | Fixed. The copy is gone. |
| The new entry has no test | Fixed. |
| The link rule in `docs/verify_sources.py` has no test of its own | No change. The function has its self-test in `scripts/check_markdown_links.py`; the call was tried by hand on a changed note. |
| `plan_tracker.py check` passes on a receipt whose file has changed | No change. A receipt states the bytes at its revision. |

## Second readers

DeepSeek V4.1 Flash high (paid) read `e03eb1bda` and rules fix first.
Mistral 5 Flash max ended at its time limit on that head without a
report; its second run read claims 2, 3 and 4 at `357108343` and rules
proceed.

| Finding | Disposition |
|---|---|
| The billing scripts end at a run name, and do not read the list of the record; an older run that is added later would enter (Mistral) | Kept. The gate then fails, since the record has no such run. |
| `qi_zero_divisor_cases.CATALOGUE` still names the live catalogue (Mistral) | True. No path of the check reads it: the live comparison passes with that file replaced by `{}`. |
| The start of the entry in place of the script matches the exact path (Mistral) | True. A test holds the command. |
| Without the live compiler a changed `compiled_sha256` in the receipt passes | True on main too. The live comparison reads it, and the script keeps its bound bytes. |
| The entry stands in no receipt | True. It holds a path and a digest check; the script it calls is bound. |
| The link rule accepts a digest outside an evidence entry, and a plan that git does not track | No change. The first is the rule of main in `check_markdown_links.py`. The second holds for this call alone: `docs/verify_sources.py` resolves each link against the files on disk, tracked or not. |
| No record in three repositories binds `gram_tail_bounds.py` | The record is `ci/compare_gram_taper.py` of gororoba-math; `pyproject.toml` names it. |

## Hosted review

Codex read `f3f44b58a`. The dispositions refer to `357108343`.

| Finding | Disposition |
|---|---|
| A compiler worker imports the script afresh and reads the live catalogue | Fixed. With the live catalogue replaced by `{}` the parent commit fails and this one matches all nine compiler rows. |
| The test of `--check` replays a retained proposal in the nightly suite | Fixed. The test hands the check to a stand-in; the replay stays in core-632. |

## Last local reader

The Advisor read `1a83c344d` and asked for a test that the check reads no
live catalogue; the test showed that none is read in the parent process,
and Codex then found the worker. Its pass over the final head timed out
twice, and Claude Sonnet 5.5 high was out of quota. DeepSeek V4.1 Flash
high, a free row, took the seat at `c7f405d71`. It confirms 14 of 16
dispositions and rules fix first on two.

| Finding | Disposition |
|---|---|
| A plan that git does not track grants the link, unlike in `check_markdown_links.py` | True; the sentence above is corrected. A hosted checkout holds tracked files alone. |
| The plan that pins a note need not be the plan it links | Kept, as in main. The pinned bytes fix the links of the note, and the linked plan must stand in the other folder. |
