# Lean citation of the stationary lift (A5-757): review

Row A5-757 and `docs/evidence/cd-lift-frames/README.md` cite `NewestLiftStationary.lean` of gororoba-math and credit
Corollary 6.5 of arXiv 0905.2987v1. Tier T2 (`workspace/review_tier.py` with `--pins`: 33 changed lines, a findings ledger, no pinned bytes).

Two readers read f78f7cc53 on one brief of five claims: `agy` on gemini-4-neon-low, and opencode on
subq-savant-1.4-free at high effort. The second reader had no shell and no access to gororoba-math, so its verdicts on
the digest and on the Lean statements read unverified. The first reader's wrapper reported a change of the shared
repository configuration during the run; its state file shows the tracking entries of an unrelated branch alone, so the
report stands. The brief is [brief.md](brief.md).

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | "The derivation above is a paper argument" contradicts the Lean section | agy | Fixed: the sentence names the parts the module proves |
| 2 | The theorems start at level 1, where a newest unit exists, and the text says every level | agy | Fixed in the README and the row |
| 3 | The summary of `lift_saddle` omits `x ≠ 0` and `Stationary x`, and that of `lift_stationary` omits the value | agy | Fixed: hypotheses and conclusions are stated |
| 4 | The claim column opens with `cd_core.cd_sign` and can be read as proved in Lean at every level | agy, Savant | Boundary: the row's proof for `cd_core` is the paper derivation, and the basis column states the limit of the Lean part |
| 5 | An archived record calls the proof of A5-757 a paper proof | agy, Savant | Boundary: `docs/archive/reviews/slice-certificates/record.md` describes its own commit |
| 6 | The Lean source is outside the second reader's sandbox | Savant | Boundary: the digest and the three statements were read against the source by the first reader and by the author |
| 7 | The multiplicity of the eigenvalue 0 is missing | Savant | Fixed: the text assigns 0 to the remaining dimensions; the term adds nothing to the sum |
| 8 | The normalization of Corollary 6.5 is missing | Savant | Fixed: norms 1/√2 give `|α|² + |β|² = 1` and `|α × β| = 1/2` |
| 9 | The run ids and the audit have no retained artifact in this repository | Savant | Boundary: the runs are read from the GitHub API; the digest is checked with `git show COMMIT:PATH \| sha256sum` in gororoba-math |

Findings: 9. Fixed 5 in dc02199bb, boundary 4. The Advisor read dc02199bb and confirmed the nine dispositions; it asked
for the pin scan, the state file and the ancestry of the cited commit, and each read came back clean.

Checks on the resolved head: `python3 docs/evidence/a5-exceptional-fibers/ledger.py --check` and
`python3 scripts/check_markdown_links.py` exit 0.
