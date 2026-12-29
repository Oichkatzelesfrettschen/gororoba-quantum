# Binding the idle-neighbor analysis record

Tier T3. `results/iqm/idle_neighbor_analysis.json` holds floats and the
gate `core-iqm-idle-neighbor-result` replays it, so
`ci/runner_image_records.py check` requires a binding. The record
merged without one, and `tests/ci/test_runner_image_records.py` fails
on `main` with 1 failed, 12 passed. The change adds the producer to
`ci/runner_image_rebind.sh` and the digest to the ledger.

## First independent pass

Gemini Neon high reads 59d939344. It confirms the failing check on
`origin/main` and the passing one at the head, the equal digests of the
ledger and the committed record, the producer as the gate's command
with `| cmp -` turned into a redirect, and binding as the class: the
two run directories and the case directory are tracked (316 files) and
the imports stay inside the arithmetic pins.

| Finding | Disposition |
|---|---|
| The new producer stood between a comment and the command the comment describes | Fixed. The producer stands after `core-641`, among the IQM analyses. |

## Second independent pass

DeepSeek V4.1 Flash high reads the same head with that result, runs the
gate's command inside the runner image (exit 0) and repeats the
placement finding. It notes that an open change of another branch
carries the same binding after `core-641`; the head now holds those
exact lines, so the two merge without a second producer.

## Advisor ruling

The Advisor reads 3a4dac7a3. Ruling: sound. The change stands apart
from the larger open change that carries the same lines because the
test is red on `main` and the scheduled workflow reads it. A trial
merge of the two heads has no conflict and holds one producer and one
ledger line.

## Checks

- `ci/runner_image_records.py write` with the producer: exit 0, one
  receipt at the ledger's image digest whose sha256 equals the
  committed record.
- `ci/runner_image_records.py check`: exit 0; exit 1 on `origin/main`.
- `tests/ci/test_runner_image_records.py`: 13 passed.
- `sh ci/pr_checks.sh lint`: exit 0. aarch64: not run.
