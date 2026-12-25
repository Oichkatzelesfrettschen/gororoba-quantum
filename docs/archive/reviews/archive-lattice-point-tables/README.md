# Review record: the point-table section of the ChatGPT-archive note and its exact checks

Pull request 1457, tier T3 by `workspace/review_tier.py` (310 changed lines on the first head). Route: pull request, merge
commit; the owner approved the section and its merge on 2026-12-25. The readers worked from one [brief](brief.md), given in its
last form with neutral paths. Raw reports stay in ignored files. The private export was outside the review: the recorded tool
calls of every reader were searched for its directory, and none opened it; one listing of a parent directory shows its name.

## Readers

| Pass | Reader | Commit | Result |
|---|---|---|---|
| 1 | agy, gemini-helium-medium, before the tier was read | `a45d96580` | four of six claims fail |
| 2 | agy, gemini-4-neon-high | `cd5d528f3` | four of six claims fail, mathematics sound; the runner reported a changed tree, which was the session's own edit of a year in the heading |
| 3 | opencode, deepseek-v4.1-flash (high) | `10eec467d` | one of six claims fails |
| 4 | Advisor | `10eec467d` | hold for the third pass, the provenance of each archive statement and the times |
| 5 | Advisor | `25401328d` | the mathematics and the script are sound; gate, privacy search, attribution and this record to complete |
| 6 | Codex, hosted round | `f10838bce` | no finding |

## Evidence

| Check | Class | Result |
|---|---|---|
| `"$PYTHON" -m pytest -q tests/scripts/test_chatgpt_archive_lattice_checks.py` | measured, Linux x64 | 2 passed |
| `ruff format`, `ruff check`, `mypy` on the script and its test | measured, Linux x64 | clean |
| The five tables of gororoba-open against the rule, row by row | computed again by all three readers from the files | equal |
| Symmetry counts 192, 24, 4, 4, 8 | computed again by passes 2 and 3 with a different method | equal |
| Each statement attributed to the conversations | the session read the quote the private table keeps for each, and the turn where the quote was too short | each is in the export; two wordings went further than their quote and were cut |
| Titles and user text of the 104 conversations against the added text | local search, titles whole and user text in runs of seven words | no title; the one shared run is the formula (a, b)(c, d) = (ac - d b*, ...) |
| `sh ci/pr_checks.sh tests` on the test | measured, Linux x64, pinned interpreter, since `pr.yml` no longer runs it | 2 passed |
| `sh ci/pr_checks.sh contracts` | the same | 82 of 83 pass; `runtime_contracts:schema_discrimination` took 17 s in the parallel run against its limit of 15 s, and passes alone in 14 s here and on `main` |

## Findings

| Finding | Pass | Disposition |
|---|---|---|
| Sentences named a function that does not compute them: the tables, the Fano lines, the half-integer roots, E_8 as the even-sum part | 1, 2, 3 | Fixed: the rule is compared with digests of the tables, the lines are checked, and the E_8 statements carry a one-line proof and [T] |
| `symmetries` miscounts outside {-1, 0, 1}^8, on an empty set and on repeated points | 1, 2 | Fixed: such inputs are refused, with tests |
| `closed` accepted a set of words that is no linear code, and words beyond 8 bits | 1, 2 | Fixed: it takes generators and spans them itself; larger words are refused |
| The controls of the rule compared it with itself, and no control reached the quarter-integer branch of `closed` | 1, 2 | Fixed: the controls are compared with the digests, and the set of all half-integer vectors must fail |
| `multiply` accepted an unknown rule and unequal lengths; `is_table` raised KeyError on another length | 2, 3 | Fixed, with tests |
| Three functions returned values without raising on a wrong one | 2 | Fixed |
| gororoba-open keeps four tables, not five | 1, 2 | Refuted: the table of 32 rows is under `curated/01_theory_frameworks/`; the note names both directories |
| The named test file of gororoba-open holds no test | 2 | Boundary: gororoba-open pull request 412 adds the tests and merges first |
| The digests do not read the files | 3 | Boundary: the note says "recorded digest"; the tests of gororoba-open read the files |
| |xy| = |x| |y| is not the quadratic identity; norm and squared norm were mixed | 1 | Fixed |
| The composing rule repeats the p-adic section | 1 | Fixed: cited there |
| "last section" points elsewhere once a section follows | 2 | Fixed |
| The times were not recorded | 2, Advisor | Fixed: measured again on the last code |
| The section named no unsupported class | 2 | Fixed |
| The source of the failing doubling rule is unnamed | 3 | Fixed: "of one conversation"; titles stay private |
| The table of 32 rows had no symmetry count; a type alias was unused | 1 | Fixed |
| `roots_in_tables` stands beside symmetry counts it does not compute | 3 | Boundary: the bullet names both functions, one for the 815 negatives and one for the counts |
| At dimension 2 both doubling rules compose, so that entry separates nothing | 3 | Boundary: dimensions 4 and 8 separate them |
| "fails from dimension 4" is checked at 4 and 8 | 3 | Fixed: the text names the dimensions |
| The message at dimension 16 spoke of every rule | 2 | Fixed: that check is gone, since the p-adic section holds it |
| The dimension statement had no proof line | 3 | Fixed |
| At dimension 4 the failing rule is the "Prather" variant of an earlier section | 3, Advisor | Fixed: cited |
| The test has no row in `ci/test_seconds.tsv` | Advisor | Boundary: the file holds hosted times, and this test has none before its first nightly run |
| Three tables carry the header "256D Basis Element" | 3 | Outside this change: a header of pinned data in gororoba-open |
