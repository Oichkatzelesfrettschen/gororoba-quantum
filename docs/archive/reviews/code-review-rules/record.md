# Code Review Rules: review record

The change adds the section "Code Review Rules" to `AGENTS.md`, which OpenAI's hosted Codex review reads
([documentation](https://developers.openai.com/codex/integrations/github)). The owner chose a trial in this repository alone
(2026-12-22). `workspace/review_tier.py` reads tier T2. Both readers read 97a232cc9 from one brief with six claims.

## Baseline and test

The hosted review left 98 findings on the 150 pull requests merged from 2026-12-10 to 2026-12-22, sorted by their titles: 53 on parallel
loops, 14 on document links, 14 on the placement of replays and fixtures, 4 on module placement, 3 on seeds, 3 on claims that belong in a
later change and 7 on a wrong statement or behavior.

The next 20 pull requests with a hosted review are read against that count and against 0.79 findings per pull request. The section
leaves when accepted findings do not rise or refuted ones do; the findings on statements and behavior, 7 in 150, are the ones the
section is written for.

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

Both readers found a precedent in the review records for each example of the section.
