# Seed lists built from a constant and an index

Tier T3, pull request 1631. The brief challenges five claims: the scan
finds such lists; a row binds the retained records to the rule; the
values collide with no other allocation; the check is deterministic; and
the callers keep their behavior and run time.

## First reader

Gemini Neon high read `2509ae0ca`. The dispositions refer to
`8ea22cc88`.

| Finding | Disposition |
|---|---|
| The rule admits subtraction, reversed and stepped ranges and other iterables | Fixed. It admits one sum over `range` with one argument. |
| A shortened record, a dropped or repeated record and a boolean seed pass | Fixed. The row holds the count of circuits of each record, and values compare with their type. |
| The constant needs no ledger row when its name holds no "seed" | Fixed. A seed or allocation row must account it. |
| The new tree test takes 14 s under six workers against a limit of 15 s, which explains one failed run | Fixed. A search for two words spares the parse of most files; the test takes 3 s. |
| `--shrink` does not read the derived rows | Fixed after the further reader. |
| About 25 other sites add an index to a constant outside this form, some without any ledger row | Outside this change. A work item lists them. |
| The values collide with no allocation | No finding. |

## Second readers

DeepSeek V4.1 Flash high (paid) and Mistral 5 Flash max read
`8ea22cc88` separately. The dispositions refer to `1c0f34620`.

| Finding | Reader | Disposition |
|---|---|---|
| The text search skips `range (n)` and an assignment broken across lines | both | Fixed, with a test. |
| A comprehension inside a larger expression, such as a sum of two lists or `sorted`, is read | both | Fixed. The value is the comprehension, bare or in `tuple` or `list`. |
| A float `base_seed` and a count that is zero, negative or boolean pass | both | Fixed, with tests. |
| A literal bound is admitted while the text says run time | both | Fixed in the text. Such a list needs a row as well. |
| Nothing ties the bound in the source to the count in the row | DeepSeek | Fixed after the further reader: a bound that is a literal or a module integer has to equal the count. A bound read at run time is the number of circuits, which the record alone holds. |
| A malformed row or a missing record ends in a traceback | both | No change. The check fails. |

## Further reader

DeepSeek V4.1 Flash high, the model of a second reader, read `832cd9972`
again and ruled on each row above.

| Finding | Disposition |
|---|---|
| The text search still skips parentheses around the target or `range` and a backslash before a line break | Fixed. A file with the words `range` and `seeds` is parsed, whatever its layout; tests hold both forms. The search takes 0.8 s. |
| A row can count other than a bound the source states | Fixed, with a test. |
| `--shrink`, the step of a pull request, does not hold derived rows to their records | Fixed. It runs the same check; a record or the allocation ledger outside a sparse checkout is read from HEAD. The hosted step failed on the ledger first; a test now removes both. |
| A shortened record passes beside a lowered count where the bound is read at run time | Accepted. Both edits stand in the diff, and the gate that byte-compares the record rejects the shortened one. |
| A record left out of a row passes | Accepted. The script names its outputs at run time; the row states which records it binds. |
| A docstring still says the bound is read at run time | Fixed. |
| `[BASE + i ...] + [999]` and `sorted(...)` stay outside both scans | No change here. The work item for other sums covers them. |
| The change to `ci/AGENTS.md` lines 82 to 84 is unrelated | No change. The file stands at its size limit, so the new words need room. |

## Advisor

The Advisor read the code on 2026-12-30, last of the local readers. It
ruled that the rows hold and asked for one repair: the `types` job checks
out `docs/` as Python files alone, so `--shrink` could not read the
allocation ledger there. The hosted run of `903a950bd` failed so, and the
run of `b5f216f8e` passes.

## Hosted round

Codex read `df58d70f4`.

| Finding | Disposition |
|---|---|
| A signed bound such as `range(+4)` counts as read at run time | Fixed. The bound goes through `integer()`; tests hold both signs. |
| A new record beside a matching count exempts new seeds without an allocation | Fixed. `--shrink` refuses a derived record whose seeds main does not retain in the same order, a moved record read under its old path; a test holds a new record, a raised count, other seeds of the same length and a move. |
