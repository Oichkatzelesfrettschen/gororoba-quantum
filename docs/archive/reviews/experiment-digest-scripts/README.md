# Review record: the scripts/ files that the experiment digest leaves out

Pull request 1432. Tier T2, printed by the workspace tier script. The question was open since finding D6 of the
[factoring subdirectory record](../factoring-subdirectory/README.md): the manifest contract read imports below
`gororoba_quantum/` alone.

## Measured before the change

On dc28220f7, five files under `scripts/` are imported by a manifest source: three draw clients by `qrng_seeds.py` and two
readout helpers by `readout_actor_family.py`. A sixth, `readout_sparse_projection.py`, is reached through a helper. The
clients admit all 145 retained draws without changing a record. No module name stands in both directories.

## Readers

| Reader | Model | Head | Outcome |
|---|---|---|---|
| agy, first seat | gemini-helium-medium | none | not run: 0 percent of the weekly quota |
| opencode | opencode-go/iceman-contributor-free | 965184734 | S1 and S2 |
| opencode | opencode-go/beam-contributor#high | 965184734 | S3 |
| Advisor | the advisor tool | 175b64675 | S4 and S5 |
| nvidia-api/auto, substitute for the first seat | nemotron-3.5-super-vl-120b-a12b, on the embedded diff | e73271a5b | all four claims hold; S6 |

| Id | Finding | Disposition |
|---|---|---|
| S1 | A collection of the actor family records the digests of its sources and refuses no difference | Fixed: the reason in `MANIFEST_EXCLUSIONS` says that the digests are recorded; a submission does compare them |
| S2 | An approved record stops matching once a manifest file changes | Boundary: `experiment_digest` is meant to do that. S5 gives the open records |
| S3 | Two scripts use the readout helpers outside any digest | Boundary: no module under `gororoba_quantum/` names either script, so they are no plan code |
| S4 | `qrng_seeds` puts `scripts/` first on `sys.path`, so a script that shares the name of a manifest source would load unhashed | Fixed in e73271a5b: each import is resolved in both orders. The test fails on the earlier contract |
| S5 | The open approvals and runs were not searched | Searched on 2026-12-25T00:05Z: no record under `results/live` of any local worktree carries the digest of main, 9d5a478b, and the actor-approval registry holds two entries of 2026-10-29 |
| S6 | The text leaves open whether `admit` returns a record, where `scripts/` stands and how the manifest spells its paths | Answered by the code: the type of `SOURCES` gives `admit` no return value, both directories stand at the repository root, and the manifest is relative to `gororoba_quantum/` |

## What stays outside

Code that runs when a client is imported, and imports a static read does not see. `_code_commit` reports uncommitted
changes of `gororoba_quantum/` alone.
