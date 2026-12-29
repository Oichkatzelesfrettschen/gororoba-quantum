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

## Advisor ruling

The Advisor reads 79334d196, the head after the last fix. Ruling: the
code is sound, with two checks before the hosted round, both made.

- A real write: over an export of gororoba-open `main`, `--only` with the
  30 nested stems and the one space-quoted file exits 0 and writes 31
  files; each equals its pin, and the 30 that gororoba-open tracks equal
  the tracked bytes.
- Two keys of which one is a directory of the other raised a raw
  `FileExistsError`. Fixed: `write_all()` refuses the pair in one line
  before any write, with a test.

The merge waits on the owner: the scheduled workflow of this repository
reads red, and this change repairs none of it.

## Hosted round

Codex reads bc20eaba0, the head with every fix above, and reports no
finding. The two commits after it merge `main` and repair the index
line of this record.

## Checks

- `--self-test`, also under `-O`: ok. Thirteen mutants of the new code
  each fail it.
- gororoba-open registry at the fetch pin: 63 failure lines before, 5
  after; at its `main`: 64 before, 6 after. Every `source_csv` of both
  commits passes `confined()`.
- `ruff` and `mypy` through `ci/pinned_tool.py`: clean.

## Limits

- The default run still exits 1 on six records of gororoba-open `main`
  whose rows were reworded after their pin, five of them present at the
  fetch pin. The sixth renders one comment line with the repository's
  new name where the pinned bytes hold the old one. Their repair belongs
  to the registry.
- A second process that swaps a directory for a link between the check
  and a rename is outside the guard.
