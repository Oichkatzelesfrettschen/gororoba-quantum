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
| The new tree test takes 14 s under six workers against a limit of 15 s, which explains one failed run | Fixed. A text search spares the parse of files without the form; the test takes 2 s. |
| `--shrink` does not read the derived rows | No change, and the docstring says so. A derived row accounts no literal. |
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
| Nothing ties the bound in the source to the count in the row | DeepSeek | No change. The bound is the number of circuits, which the record alone holds. |
| A malformed row or a missing record ends in a traceback | both | No change. The check fails. |
