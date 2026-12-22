# Lean and Rocq citations in five findings rows: review record

The change adds to the basis cells of A5-225, A5-227, A5-378, A5-723 and A5-767 the theorems of gororoba-math at f3f032035 that prove them or
a part of them, each with its path and SHA-256. That commit passed the full Lean gate and the Rocq workflow. The first reader read the edit
before its commit, the second one read a commit that the branch replaced with the fixes below, both from one brief with four claims.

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
| 4 | Savant (medium, low) | the cells of A5-767 and A5-225 leave out that the star is the identity | Fixed: both name it, and A5-225 points at the comparison of the sign tables in A5-629 |
| 5 | Savant (low) | `B_t` needs 1/2, and the cell of A5-723 says "commutative ring" | Fixed: the Lean product is twice that of `B_t`, and the cell says so |
| 6 | Savant (low) | A5-227 rests its lower bound on the sample | Refuted: the sentence describes the run of 2026-11-08, and the proof that follows it in the same cell gives the value at generic pairs |

## Validation

`python3 docs/evidence/a5-exceptional-fibers/ledger.py --check`: exit 0. `pytest tests/test_a5_findings_ledger.py tests/scripts/test_results_index.py`: 26
passed. `scripts/check_markdown_links.py`: every link resolves.
