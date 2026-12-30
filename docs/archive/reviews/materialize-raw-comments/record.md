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

Codex reads 4b1efabcf and reports no finding. The round was requested
before the fixes above were pushed. The commits after it change self-test
cases, comments, docstrings and the fixture writer, and leave the code of
`encode()` and `render()` as it was.

## Advisor

The Advisor reads be5dc7b45 with the findings above and rules the change
sound. It asks for no code change.

## Second independent pass

Mistral 5 Flash (vibe, thinking max) reads be5dc7b45 and confirms the five
claims, with these findings:

| Finding | Disposition |
|---|---|
| The module docstring says "comment lines as they stand"; a row of two cells that begins with `#` is quoted | Fixed. It names a line of one cell. |
| The docstring of `encode()` says csv.writer writes every line | Fixed. |
| No self-test case holds a character above U+FFFF, so a return to escaped output passes | Fixed by a case; that mutant fails. |
| The fixture writer leaves U+007F raw, which TOML refuses | Fixed, with a case; the mutant without the escape fails. |
| The two mutants joined to `ragged` and to the absence of `headless` survive | No change, for the reason above. |

It also finds that three records of gororoba-open (PC-0003, PC-0004 and
PC-0005) match the new rendering alone.

## Checks

- `--self-test`, also under `-O`: ok.
- gororoba-open `main`: 6 failure lines before, 5 after. With its five
  reworded records restored the default run exits 0 and writes 171 files.
- `ruff` and `mypy` through `ci/pinned_tool.py`: clean.
