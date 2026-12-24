# Lean and Rocq citations in five findings rows: review record

The change adds to the basis cells of A5-225, A5-227, A5-378, A5-723 and A5-767 the theorems of gororoba-math at f3f032035 that prove them or
a part of them, each with its path and SHA-256. That commit passed the full Lean gate and the Rocq workflow. The first reader
read the edit before its commit; its run ended with exit 5, since the commit fell inside the run. The second one read a replaced commit
that already held the fixes 1 and 3. No reader of the pair saw the fixes 4 and 5; the Advisor and the hosted round read them. Both had one
brief with four claims.

## Readers

| Reader | Route | Outcome |
|---|---|---|
| agy `gemini-4-neon-low` | `workspace/agy-review.sh` | 3 findings; it compared every digest and namespace |
| opencode `opencode-go/subq-savant-1.4-free#high` | `workspace/opencode-redteam.sh --visibility public` | 4 findings; its shell and the gororoba-math checkout were denied, so it read the rows and the records here |

## Dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy (medium) | A5-225 calls the Lean relation the joint law at every level, and it holds for nonzero distinct indices in different halves alone | Fixed: the cell states the relation and its indices |
| 2 | agy (low) | the `updated` cells of A5-378 and A5-723 change | Kept: the rows change on that day |
| 3 | agy (low) | the Rocq theorems stand in the functor `SplitKernelBlocks` | Fixed |
| 4 | Savant (medium, low) | the cells of A5-767 and A5-225 leave out that the star is the identity | Fixed: both name it, and A5-225 points at A5-629, which holds the comparison of the sign tables at levels 1 to 6 |
| 5 | Savant (low) | `B_t` needs 1/2, and the cell of A5-723 says "commutative ring" | Fixed: the Lean product is twice that of `B_t`, and the cell says so |
| 6 | Savant (low) | A5-227 rests its lower bound on the sample | Refuted: the sentence describes the run of 2026-11-08, and the proof that follows it in the same cell gives the value at generic pairs |

All are fixed in the commits of the branch, 554863644 and the one that adds the section below.

## The Advisor

The Advisor read 7a6206e4d with these dispositions.

| # | Point | Disposition |
|---|---|---|
| 7 | A5-225 leaves out the two-block kernel, of which its pairs are a case | Fixed: the cell cites `kernel_blocks` |
| 8 | which levels the comparison of the sign tables covers | A5-629 names levels 1 to 6, and A5-225 needs 4 and 5 |
| 9 | `ci/gororoba_math.pin` names a commit without `CdSplitKernelBlocks.v` | Boundary: `math_sources.py` reads the `.sha256` ledgers and the evidence entries of `research_state.json`, and neither cites the file; the cells name their own commit and digest |
| 10 | `B_t` itself follows where 2 is invertible, not over the reals alone | Fixed |

## Validation

`python3 docs/evidence/a5-exceptional-fibers/ledger.py --check`: exit 0. `pytest tests/test_a5_findings_ledger.py tests/scripts/test_results_index.py`: 26
passed. `scripts/check_markdown_links.py`: every link resolves.
