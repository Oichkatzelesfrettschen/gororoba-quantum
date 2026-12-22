# Code Review Rules: review record

The change adds the section "Code Review Rules" to `AGENTS.md`, which OpenAI's hosted Codex review reads
([documentation](https://developers.openai.com/codex/integrations/github)). The owner chose a trial in this repository alone
(2026-12-22). `workspace/review_tier.py` reads tier T2, and T3 as a change of what the guide asks. Both readers read 97a232cc9 from one
brief with six claims.

## Baseline and test

The hosted review left 98 findings on 69 of the 125 pull requests that carried one, of the 150 merged from 2026-12-10 to 2026-12-22:
0.78 per reviewed pull request. 92 were answered fixed, 3 refuted, 2 boundary and 1 otherwise. Sorted by hand from their titles, 53 concern
parallel loops, 14 document links, 13 the placement or coverage of tests and replays, 4 module placement, 3 seeds, 3 claims that belong
in a later change, and 8 a wrong statement or behavior. The message of 97a232cc9 says 91 and 7, from a sort by pattern that put a finding
of PR 1342 among the replays.

The next 20 pull requests with a hosted review are read against these counts. The section leaves when accepted findings do not rise or
refuted ones do. The 8 findings on statements and behavior, 0.06 per reviewed pull request, are the kind it is written for, so a change
in the mix of pull requests can move the total without it.

The guide grows from 308 to 331 lines. Codex reads at most 32,768 bytes of nested guides (`agents-chain-size` of the lint lane): the
section first passed that by 144 bytes at `ci/` and 134 at `kaggle_kernel/`, and was shortened without a change of its rules. A nested file would hide the section from most changes, since it applies to every directory.

## Readers

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `workspace/agy-review.sh` | 2 findings |
| opencode `opencode-go/subq-savant-1.4-free#high` | `workspace/opencode-redteam.sh --visibility public` | 3 findings; its shell was denied, so it checked by reading |

## Dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy (high), Savant (medium) | "a comparison of a record with its own producer" flags every replay gate, and a stated value from the same code would pass | Fixed: the rule names a result whose one check is a recomputation by the code that wrote it, and leaves the replay gates out |
| 2 | agy (medium), Savant (low) | the opening paragraph can be read as dropping the rules above | Fixed: it says that they all still apply |
| 3 | Savant (low) | the mutation clause restates the hardware-probe rule in a weaker form | Fixed: a hardware probe keeps its own mutation test, named by its section |

The three are fixed in bdc7d5ea4. The run of agy ended with exit 5: its state file shows that another session's branch entry changed
in the shared Git configuration, and the tree of the branch did not change.

Both readers found a precedent in the review records for each example of the section.

## The Advisor

The Advisor read the head with these dispositions and upheld them. It asked for a sort by hand, the fixed and refuted counts, the tier and
the size of the guide; this record holds each. The owner was offered further readers and chose none (2026-12-22).
