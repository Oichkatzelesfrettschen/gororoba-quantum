# Review record: mission synthesis status and conclusions (gororoba-quantum PR 1414)

Tier T2 by `workspace/review_tier.py`. Route: pull request, merge commit. The change lands branch
`ascella-synthesis-collection-status`, the later rework of `ascella-synthesis-canceled-job`, after the owner chose on
2026-12-24 to land the rework and remove the other. It merged as 1b8280dba on 2026-12-24 with every check of the full
suite passing on head e5a51558e. The readers read the change on one [brief](brief.md). Raw reports stay in ignored
files. The record was filed after the merge, where the review rules ask for it before; the findings and fixes it lists
all predate the merge.

## What the change does

`scripts/mission_algebraic_synthesis.py` reads the `qd-collection-v1` record of Ascella job 4c4f0273 and reports it
canceled with 0 samples, where the record on `main` read `PENDING_COLLECTION`. Each conclusion derives from a computed
value under an evidence class (exact, device, simulated), and the record's schema becomes
`mission-algebraic-synthesis-v2`. The regenerated record carries the Mission 1 bootstrap that the generator on `main`
already produced (1.997447 with standard error 0.000368, seed 47034); the record committed on `main` (0.99871, seed
37948) predated that generator.

## Readers and findings

| Finding | Reader | Head read | Disposition |
|---|---|---|---|
| The collection reader accepted a blank status, a boolean or negative sample count and a non-mapping status block, and ignored the data block's job and status | `agy` on `gemini-helium-medium` | f8504265b | fixed in 0a0f43457, each refused and tested |
| The sedenion conclusion key dropped the domain of its count | `agy` | f8504265b | fixed in 0a0f43457: the key ends `_on_basis_pair_sums` |
| The provenance source named the ANU draw for a `repro:` seed | `agy` | f8504265b | fixed in 0a0f43457 |
| The conclusions test varied one input, and one count was asserted as positive only | `agy` | f8504265b | fixed in 0a0f43457: each exact count is asserted and varied |
| Two exact counts were computed twice | `agy` | f8504265b | fixed in 0a0f43457 |
| An analysis report is not matched to the job id | `agy` | f8504265b | boundary: the retained analysis reports carry no job id field, and the report path names the job's run directory |
| A non-mapping record or data block passed or raised another error class, and a report without a status raised a key error | `opencode-go/beam-contributor` | 0a0f43457 | fixed in 34b66e690 |
| A `qrng:` reference to an Outshift or Quandela draw read as an ANU seed | `opencode-go/beam-contributor` and `opencode-go/iceman-contributor-free`, independently | 34b66e690 | fixed in 36fbfec2a: the label follows the reference's source directory, and a test holds the label table equal to the seed module's registry |
| The data block's status compared case-sensitively with the envelope's | `opencode-go/iceman-contributor-free` | 34b66e690 | fixed in 36fbfec2a |
| The 512 Clifford blade triples ran as a serial loop, against the rule that such loops go through `parallel.py` | hosted Codex round | 36fbfec2a | fixed in e5a51558e: eight items of `ordered_map`; thread answered and resolved |

The `agy` run exited 5 (a change seen in the repository during the run). The change was two branch tracking entries
that another session wrote to the shared configuration; the reviewed worktree was clean, and the report stands.

The Advisor read the change at 34b66e690, after the second fix. It raised no objection to a disposition above and
held the hosted round until five checks ran, none of which an earlier reader had run:

- The sha256 of each of the three changed files, as on `main`, appears in no tracked file of gororoba-quantum,
  or of the sibling repositories that pin its files by digest, so the record changes in place.
- `ci/seed_provenance.py --check` and `--runtime` exit 0 (1329 seed literals accounted, 144 retained references match
  the runtime ledger).
- `scripts/hypercomplex_libraries.py --out docs/state/hypercomplex-libraries --check` exits 0.
- The collection reader accepts all 185 retained `qd-collection-v1` records under `results/quandela` and refuses none,
  before and after the last fix.
- The free reader pair read the current head; the first free run had produced one report on an earlier head.

After each fix the regenerated record equaled the committed one byte for byte, and `ruff`, `mypy` and the script's 10
tests passed.

## Branches after the merge

`ascella-synthesis-collection-status` and its worktree are removed, locally and on origin. The earlier branch
`ascella-synthesis-canceled-job` held one commit on the same three files; its lines that `main` lacks are earlier forms
of the merged logic (returned shots where the merged reader reports samples, and differently named conclusion keys).
The owner chose on 2026-12-24 to remove it, locally and on origin, so its commit id is left out of this record.

## Residual risk

No gate replays the synthesis record, so a later generator change can leave it stale again, as it was on `main`.
