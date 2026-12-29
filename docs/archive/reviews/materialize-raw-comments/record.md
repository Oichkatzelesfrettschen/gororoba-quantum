# The CSV materializer writes a comment line without quoting

Tier T1. `scripts/materialize_gororoba_csv.py` gains a sixth rendering for a
row of one cell that begins with `#`.

## First independent pass

Gemini Helium medium reads 4b1efabcf on five claims and confirms three:
the rendering differs from the ragged one on such rows alone, an added
rendering admits no unpinned bytes, and the fixture writer keeps the
meaning of every earlier case.

| Finding | Disposition |
|---|---|
| Four mutants of the condition survive the self-test: `#` anywhere in the cell, `#` after spaces, any cell that does not begin with h, and the branch taken in the spaced rendering | Fixed. The fixtures gain a cell with a leading space before `#` and a comment row in the spaced rendering; ten mutants each fail. |
| Two more survive: the branch joined to `ragged`, and to the absence of `headless` | No change. No entry of `DIALECTS` separates them from the code. |
| A comment names a quote and a comma, and leaves out a line break | Fixed. |
| The fixture writer escapes a character above U+FFFF in a form TOML refuses | Fixed. It writes the character itself. |
| The uniqueness loop passes over the ragged fixture | No change. That fixture also holds a comment row, so two renderings match it. |

## Hosted round

The round was requested while the head was still 4b1efabcf, before the
fixes above were pushed. The commit after it changes self-test cases,
one comment and the fixture writer, and leaves `encode()` and
`render()` as they were.

## Checks

- `--self-test`, also under `-O`: ok.
- gororoba-open `main`: 6 failure lines before, 5 after. With its five
  reworded records restored the default run exits 0 and writes 171 files.
- `ruff` and `mypy` through `ci/pinned_tool.py`: clean.
