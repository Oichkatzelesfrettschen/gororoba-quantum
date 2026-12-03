# Review: gororoba-quantum PR 1145, formal target 2 cited as proved

Reviewers (owner's selection, question tool, 2026-12-03): no local reviewer; the Advisor last; then one hosted Codex
round. The change edits `docs/notes/topics/a5-exceptional-fiber-status.md`: formal target 2 reads "alternating" for
"skew", the "Machine-checked" row names the identity, and a paragraph cites
`Matrix.schur_pfaffian_six_universal` by gororoba-math path, sha256 and merge commit 4d20c2bce. The gororoba-math
review of the theorem itself is `docs/archive/reviews/pfaffian-block-specialization/record.md` there.

## Advisor

| # | Finding | Resolution |
|---|---|---|
| 1 | The draft said the identity also holds in the quotient rings to which A5-594 reduces; no check in the change establishes that the reduced Rees matrices are alternating, which is the owed A5-593 certificate | Fixed: the sentence is removed |
| 2 | "binds" overstated `ci/compare_pfaffian.sh`, an on-demand comparison on integer cases | Fixed: "compares ... on integer cases, on demand" |
| 3 | "pull request 169" read as a gororoba-quantum pull request | Fixed: "gororoba-math pull request 169" |
| 4 | The review record had to be committed before the Codex round | Fixed: this file |
| 5 | Other lines of the note might still call target 2 open | Checked: the "Machine-checked" row omitted it and now names it; rows T1 to T7 and the A5-593 evidence row state no target-2 status |
| 6 | The PR body placed the comparator calibration at the merged head | Fixed in the PR body: the calibration ran at 328b5236d with the hole configuration of the merged head |

## Pull request 1149: claims row A5-593

The basis of row A5-593 of `docs/evidence/a5-exceptional-fibers/ledger.tsv` said the identity was "not proved for a
general skew matrix"; it now cites the theorem by path, name, sha256 (checked with `git show 4d20c2bce:PATH | sha256sum`)
and commit, and names the two items gororoba-math owes before the theorem applies to the E8-bar Rees matrices. The owner
chose no local reviewer. The Advisor found that the draft body claimed a `ledger.py --check` lane without a caller
(`tests/test_a5_findings_ledger.py` is the caller in the `tests` lane), that the cell named one owed item where the
gororoba-math row names two, and that the gororoba-math pin needed a read: `gororoba_quantum/math_sources.py` checks
only cited Rocq `.v` sources, so the Lean citation is a reference that no gate resolves and the pin stays at
f69cf7506. A search for "general skew" and "not proved for a general" found no other stale claim.

The cited commit is fully gated: the `lean` and `rocq` push runs on gororoba-math main for 4d20c2bce read success.
