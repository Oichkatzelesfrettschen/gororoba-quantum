# Arc log parser review

The T2 brief challenges five claims. `arcs_num.parse` refuses every
input that ends in a dangling sign, operator or exponent.
`parse_limit_text` refuses a limit log cut before its final newline.
The parsed values of the four retained slices and four retained limit
logs equal those of the base parsers. The coefficient grammar accepts
every line Singular prints for these logs. No other caller depends on
the lenient behavior.

## First independent pass

Gemini Helium medium reads 0b35f8be2 and returns `proceed`. Its
worktree remains clean. The dispositions refer to b696a29ff.

| Finding | Disposition and evidence |
|---|---|
| F1a, exponent index and repeated block unchecked | Fixed. A coefficient line must carry the exponent of its position, and a second `G j` block raises. |
| F1b, lines before the first block ignored | Boundary at this head. Singular prints its own preamble there. The second pass narrows it. |
| F1c, `splitlines()` ends a line at a carriage return | Fixed. The parser splits on the newline alone, and `\r\n` and a form feed raise. |
| F2, six tail cases fail on the base by exception type | Boundary. The base raised `SympifyError` there. Twelve further cases fail on the base by silent acceptance. A whole-line cut gains a test. |
| F3, `arcs_num.parse` joins text across spaces and reads an empty input as zero | Boundary. Singular wraps long polynomials across lines, and the retained inputs rely on the join. |
| F4, a leading-zero integer raised `SympifyError` | Fixed. The factor grammar admits `0` or a nonzero-led integer. |

## Second independent pass

Nemotron 3.5 Lightning and Flint 1.1 read b696a29ff. The first returns
`proceed` with no finding. The second returns `fix first`; it measures
that 643 unique retained inputs parse, that every byte cut of the four
logs raises, and that the digests of the base values hold. The
dispositions refer to 4f3a97d83.

| Finding | Disposition and evidence |
|---|---|
| S1, blocks in the order G 3, G 2, G 1 parse | Fixed. Block `G j` must be the next in order, and a test swaps two blocks. |
| S2, a coefficient line before the first block is dropped | Fixed. Such a line raises; other preamble lines pass. |
| S3, a cut of `arcs_num` input at a term boundary reads as a shorter polynomial | Boundary. `a*b+c` cut to `a*b` is a well-formed polynomial, and the grammar cannot tell it from a whole one. The test digests of the parsed values catch such a cut in the four retained slices. |

## Last review

The last reviewer requires a hand-written record without local paths
and a check of the branch for ledger ids and absolute paths. Both
hold: the search of commit messages, diff and pull-request body finds
none.

One commit body of the branch exceeds 72 columns. No gate reads the
width, and a rewrite of pushed commits needs a forced push.

## Validation

- `GOROROBA_WORKERS=2 sh ci/pr_checks.sh tests
  tests/scripts/test_arc_log_parsers.py
  tests/test_a5_x_arc_certificates.py -n 2`: 76 passed at 4f3a97d83.
- The first test file against the base parsers: 18 failed, 8 passed.
- `sh ci/pr_checks.sh lint`: pass.
- Hosted `full.yml`: not run; it runs nightly.
