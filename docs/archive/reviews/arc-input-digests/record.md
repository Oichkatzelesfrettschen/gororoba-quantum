# Arc slice input digest review

The T2 brief challenges five claims. Every file a numeric arc slice
reads passes a sha256 check against a table of thirteen paths. A
relation or quotient list cut at a term boundary, which parsed as a
shorter list, is refused. The parsed values of the four retained
slices keep their digests. The new tests fail on the old code and
cannot pass with an unchecked read. No other caller of `arcs_num`
breaks.

The generator and relation lists end without a terminator, and their
producers are retained runs, so a digest of the whole file stands where
a terminator line would. A new input needs a table entry.

## First independent pass

Gemini Helium medium reads 9c5397e99. Its worktree remains clean. On
`origin/main` it cuts `quotient.txt`, `w8_k2.rel` and `iso_k2.rel` at
the last sign and the slice accepts each with one term fewer; on the
head each raises. The dispositions refer to a650960eb.

| Finding | Disposition and evidence |
|---|---|
| F1, a link or a `..` path to another pinned input passes | Fixed. The table is keyed by the path as written, so the bytes meet the digest of the path they were reached by. A test links the quotient list to a relation list and expects the refusal. |
| F2, the read test traps `Path.read_text` alone | Fixed. The test counts every `Path.open` against the digest checks and shadows the builtin `open` in the module. Two planted reads, one in place of a check and one beside it, each fail it. |

## Second independent pass

One free OpenCode reader (Iceman) reads a650960eb and finds no defect;
the other seat of the pair returned no report.

| Finding | Disposition and evidence |
|---|---|
| S1, a read through `os.open` or `io.open` escapes the count | Boundary. The module holds one read, `Path.read_bytes` inside the check, and no such call. |

## Advisor ruling

The Advisor rules last and accepts every disposition. The digests of
the two changed files before the edit match no tracked pin.

## Validation

- `sh ci/pr_checks.sh tests tests/scripts/test_arc_log_parsers.py -n 2`:
  51 passed.
- `sh ci/pr_checks.sh lint` and `types`: pass.
- The whole suite: not run locally.
