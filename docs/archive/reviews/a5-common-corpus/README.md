# Review record: common corpus, bundle manifest and identifiability outline (pull request 1155)

The owner selected no command-line reviewer for this pull request; the Advisor reviewed it last. The Advisor read
`docs/evidence/a5-common-corpus/README.md` and the ledger row at commit `9ec8a02a4`, with the producer's recorded
results and the hosted check results; it did not read the producer or its tests line by line.

## Findings and resolution

| Finding | Verdict against the source | Resolution |
|---|---|---|
| The corpus directory had no citing ledger row, and the first hosted run failed `test_a5_findings_ledger` | Confirmed by the hosted log | Row A5-745 cites the directory |
| The manifest did not pin the five inputs that the gororoba-math generator of the Iso column proof requires by sha256 | Confirmed: the generator's pin list named files absent from `source_hashes.sha256` | The five files are pinned at the same digests |
| The manifest pins `gororoba_quantum/cd_core.py` and the producers by full digest, and no gate runs `sha256sum -c` on the list | Confirmed: `ci/gates.json` holds no such gate | Stated as residual risk in the pull-request body; a drift is visible on replay only |
| The Iso certificate row did not say how it relates to the germ hypothesis | Confirmed | After the merge of the germ-equality record the row names A5-744, and the manifest states why A5-743 keeps status `survives` |
| The Python and python-flint versions in the README were not read from the interpreter | Confirmed | Read on the compute host: Python 3.14.9, python-flint 0.9.0 |

## Hosted Codex round

Codex reviewed commit `546d506373` and posted one finding, fixed in `77f3c2413`.

| Finding | Verdict against the source | Resolution |
|---|---|---|
| P1: `sign_rows` computes the independent rows of both sign tables in a serial comprehension outside `parallel.py` | Confirmed | `sign_row` is a module-level worker and the `cd_core` table maps through `parallel.ordered_map`; `corpus.json` keeps its bytes and the manifest pins the new producer digest |

## Limits

The corpus is a finite set of exact cases; it states no theorem beyond them. The Rust reproduction lives in another
repository and compares against this record only.
