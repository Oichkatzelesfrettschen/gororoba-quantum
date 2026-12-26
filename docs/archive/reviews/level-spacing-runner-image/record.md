# Review record: bind the level-spacing record to the runner image

Pull request 1493, tier T3 by `workspace/review_tier.py` (a change under `ci/`). The brief is `brief.md` beside this file.

## Reconciliation

| Reader | Commit read | Findings | Disposition |
|---|---|---|---|
| opencode auto-t3 (iceman-free; the paid DeepSeek row stood at its weekly ceiling) | 3ec7bb452 (the binding commit) | none; confirmed the byte-exact `--check` of scripts/cd_gram_level_spacing.py, the ledger sha256, and that every other replayed cd-gram record is float-free; noted that `compared_records()` does not detect `script.py --check FILE` | the note is a boundary of the detector, covered here by the gate's explicit `replays` list |
| agy (gemini-4-neon-high) | db481b194 (merged with main) | none; checked each `exempt` category against this record and found no file pinning its sha256 | accepted |
| Advisor | db481b194 | asked for `check` on the merged head (rc=0, image digest unchanged at 9aa3928f), the reader text moved from the pull-request body to this record, and the hosted round | done |

## Validation

- `python3 ci/runner_image_records.py write sh -c 'GOROROBA_WORKERS=6 "$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --out docs/evidence/cd-gram-level-spacing/result.json'`: exit 0; the record came back with sha256 e090d811, its bytes on main.
- `python3 ci/runner_image_records.py check` on the merged head: rc=0.
- `python3 -m pytest -q -m "not audit" -n 6 tests/ci` on the merged head: 225 passed.

## Hosted Codex round

Codex read c898e7011 and posted a clean comment at 2026-12-26T06:10Z, with no findings and no threads.
