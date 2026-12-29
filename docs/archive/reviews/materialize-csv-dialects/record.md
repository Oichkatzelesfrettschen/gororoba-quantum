# Registry CSV dialect review

The T2 brief challenges six claims. A rendering is written only when
its sha256 and size equal the pins of its record. On the checkout at
the fetch pin 257 of 320 records reproduce, against 213 before; 6
match no rendering and 57 name a subdirectory, which the containment
rule refuses as before. A failing record leaves `data/csv` unchanged.
One run names every failing record and changes no verdict. The
self-test holds each rendering. No ragged or quoted input yields
accepted bytes that differ from the pin.

The 44 recovered records differ from the plain rendering by CRLF
lines (34), rows shorter than the header (8) and a first line that is
no header (2). Of the 6 that remain, five carry rows reworded after
their pin and one a quoting the rows do not hold; the companion
repository's main holds the same six records.

## First independent pass

Gemini Helium medium reads 884c9b7dd. Its worktree remains clean, and
no record that reproduced before fails. The dispositions refer to
8d7a066d6.

| Finding | Disposition and evidence |
|---|---|
| F1, the counts 314 and 270 include the 57 refused records | Fixed. The commit message states 257 and 213, 6 and 57. |
| F2, a missing-rows or disagreement error drops earlier failures | Fixed. Both join the one error, and a self-test case holds the three kinds together. |
| F3, two of four renderings are subsumed in the self-test | Fixed. Four sources are each reproduced by one rendering alone, and the self-test asserts it. |
| F4, `source_size_bytes = true` passes the type check | Fixed. A bool is refused, with a self-test case. |

## Second independent pass

One free OpenCode reader (Iceman) reads 8d7a066d6 and reruns the
default run: exit 1 and 63 lines, 57 and 6. The other seat of the pair
returned no report. The dispositions refer to 6c8147fed.

| Finding | Disposition and evidence |
|---|---|
| S1, a name no record carries is dropped when a selected record fails | Fixed. The name joins the error, with a self-test case. |
| S2, the program prefix stands on the first line alone | Fixed. Each line carries it. |

## Advisor ruling

The Advisor rules last and accepts every disposition. No outside
reader read 6c8147fed before the hosted round.

## Validation

- `scripts/materialize_gororoba_csv.py --self-test`: exit 0.
- `pytest tests/test_cli_self_tests.py -k materialize`: 1 passed.
- The default run on the pinned checkout: exit 1, 63 lines.
- `--only` for the three CSVs `verify.py` reads: exit 0, bytes equal
  to those of the base script.
- `sh ci/pr_checks.sh lint` and `types`: pass.
- The whole suite: not run locally.
