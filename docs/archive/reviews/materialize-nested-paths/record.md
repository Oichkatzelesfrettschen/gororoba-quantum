# The CSV materializer admits a file below data/csv

Tier T2. `scripts/materialize_gororoba_csv.py` gains a fifth rendering
(a cell that holds a space is quoted) and admits a `source_csv` below
`data/csv` at any depth. The owner chose the quoting route for the one
record it settles, and asked for a red-team read of the subdirectory
rule with the Advisor resolving what was left.

## The subdirectory rule

One reader (DeepSeek V4.1 Flash high) recomputed the data at the fetch
pin of gororoba-open: 57 records, 30 files, two directories at depth
one, each reproducing its pins. It attacked five options. The Advisor
ruled on each:

| Option | Ruling |
|---|---|
| Admit a path below `data/csv` | Adopted, at any depth, with a per-component allow-list in place of a deny list, staging at each file's own path, and a refusal of a linked or misplaced component before a write. |
| Flatten the 57 records in gororoba-open | Rejected. 102 files of gororoba-open name those paths, Rust readers and its CI among them. No base name collides across the two directories. |
| Pass over the 57 | Rejected. Rust readers open the files. |
| Route them through the retained archive | Not needed; the default run would still exit 1. |
| Admit the two directory names alone | Rejected. It is path-specific code. |

The reader also found that staging by base name misroutes two files of
one name. Reproduced on the earlier code as writes: the second file's
bytes land in the first path, and a subdirectory that is a symbolic
link takes a write outside the checkout.

## First independent pass

Gemini Helium medium reads 9845c7622: 42 spellings against
`confined()`, 12 planted trees against `write_all()`, 15 rows against
`csv.writer`, both registries and ten mutants, with no finding there.

| Finding | Disposition |
|---|---|
| With no file to write and `ROOT/data` a symbolic link, `write_all()` created `csv` through the link | Fixed. A run with no file returns before any directory is made; the self-test plants that link. |
| A comment held a repeated fragment, and the docstring credited `csv.writer` for the fifth rendering | Fixed. |

## Second independent pass

Iceman contributor (free) reads the head with those fixes and confirms
the counts, the dialect on both registries and the ten mutants.

| Finding | Disposition |
|---|---|
| `write_all()` trusted its caller for the spelling rule: a direct call with a parent step or an absolute path wrote outside `data/csv` | Fixed. `write_all()` refuses a key that `confined()` refuses, before any write; the self-test calls it with three such keys. |
| The docstring still named `csv.writer` quoting for every rendering | Fixed. |

## Checks

- `--self-test`, also under `-O`: ok. Twelve mutants of the new code
  each fail it.
- gororoba-open registry at the fetch pin: 63 failure lines before, 5
  after; at its `main`: 64 before, 6 after. Every `source_csv` of both
  commits passes `confined()`.
- `ruff` and `mypy` through `ci/pinned_tool.py`: clean.

## Limits

- The default run still exits 1 on five records reworded after their
  pin and on one record of gororoba-open `main`; their repair belongs to
  the registry.
- A second process that swaps a directory for a link between the check
  and a rename is outside the guard.
