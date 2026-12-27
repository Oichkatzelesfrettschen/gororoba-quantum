# Reconciliation: a test seed moved into the seed ledger

Change: `tests/scripts/test_repeated_ones.py` takes value 8332, index 0 of
`docs/evidence/anu_qrng/draw-2026-12-27T032845Z.json`, where it held the literal 7; one allocation row. Read at
ddceb7399 by agy on gemini-helium-medium (first pass, the brief without its last section), then by two free OpenCode
readers on the same head with the first pass's dispositions ([brief.md](brief.md)): iceman-free and
nemotron-3.5-lightning-free, both without the high variant, which the route refuses.

| Claim or finding | Reader | Disposition | Evidence |
|---|---|---|---|
| The two seed tests fail on main through this literal alone and pass on the head | all three | survives | `text_literals` on the file of main gives one key, `default_rng` 7, shard 0, in no ledger section; on the head the tree test and all eight code shards pass |
| 8332 is index 0 of a well-formed draw that no other row takes | all three | survives | `raw` equals `values`, the digest matches, the key shape is the one shape of all 150 draws, and the (record, index) pair occurs once across the four sections |
| The assertion does not depend on the seed | all three | survives | replicates against the direct recomputation hold at rtol 1e-10 for 8, 9 and 13 seeds tried, with nonzero spread |
| The inline comment follows the pattern of the `default_rng` rows | agy | narrowed, no change | The allocation row matches the 27 existing rows; the comment uses the form `# index N of RECORD` of other seed constants, where two older `default_rng` sites say `# ANU QRNG PATH index N`. Both cite the draw and index, as the seed rule asks |
| The pull-request workflow cannot catch an unaccounted literal | iceman-free | boundary, recorded as open work | `pr.yml` runs `ci/seed_provenance.py --shrink` alone. `--check` takes 14 s on a full tree (measured on the build host; the reader measured 8 s), but the workflow's sparse checkout leaves out the JSON files under `docs/` that hold the ledger and the draws, and `--check` also reads the retained manifests under `results/`. A check for the workflow needs those two directories in the checkout and a mode that reads code literals alone |
| No other test file holds an unaccounted seed | iceman-free | survives | all eight code shards and the tree test pass on the head |
| A test must take its seed from a named constant | iceman-free | refuted | the seed rule asks for a draw, its index and a citation; the import by name applies to a job that reproduces an earlier result |
| A reader changed the seed in its working copy | nemotron-3.5-lightning-free | boundary | The second reader edited the test in its review copy (the seed replaced by a placeholder) against the brief, then reported the copy as differing from the head. The branch and its worktree hold 8332 at ddceb7399; the review copy was restored |

## Last reviewer

The Advisor read the three reports against the diff and the ledger checker and confirmed the eight dispositions. It
asked for three things, all done: the whole of `tests/ci/test_seed_provenance.py` run on the head before the merge
(84 passed), the count of draws stated as all 150, and the workflow gap recorded as open work outside this change.

