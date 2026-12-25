# Review record: IQM job limits after the Emerald increase

Subject: `docs/evidence/iqm-job-limits/` and two sentences of `docs/notes/iqm/README.md`, pull request 1473, tier T2. The
brief gave six claims, each with its falsifier: the table equals the retained files, five targets are unchanged, the
executions arithmetic, the digests, the reason to keep the earlier snapshot, and that no current text gives the old
Emerald limits as live.

## Readers

| Reader | Commit | Outcome |
|---|---|---|
| agy, gemini-4-helium-medium | `439445fff` | Table, arithmetic and digests confirmed; three findings |
| opencode, Iceman | `1f9af990d` | Table, arithmetic and digests confirmed; three findings |
| opencode, Beam | `1f9af990d` | Table, arithmetic and digests confirmed; one finding |
| Advisor | the head with this record | Upheld every disposition but the script list, which still omitted two readers |

## Findings

| Finding | Disposition |
|---|---|
| The station-control version has no retained source | Fixed: the six `artifacts/about.json` answers are retained and indexed |
| `docs/design/packed-pauli-response-current-balance.md` states the old limits in the present tense | Boundary: the admission plan and the plan inventories bind that file by sha256, so it keeps its bytes. An edit made at `1f9af990d` is reverted; the IQM notes link the new limits |
| The list of scripts that read the earlier snapshot is incomplete (three readers, then the Advisor) | Fixed: the record names the five scripts, the default of `iqm_platform.py check` and the one test that a search for the path in `scripts/`, `gororoba_quantum/`, `ci/` and `tests/` returns |
| `iqm_platform.py check` refuses the new directory, although its index has the schema of a full run | Fixed: the record says it holds 13 files of a run and that the check expects all of them |
| "A snapshot run" reads as if the directory were the whole run | Fixed by the same sentence |

Two readers accepted the edited design note at `1f9af990d`; neither saw that its bytes are pinned. The author's own check
of the pins found it.

## Checks

- `scripts/iqm_platform.py check` passes on the earlier snapshot and passed on the whole new run before the subset was
  taken.
- Size and sha256 of the 13 files equal the index.
- `scripts/check_markdown_links.py` and `ci/check_us_spelling.py origin/main` pass.
