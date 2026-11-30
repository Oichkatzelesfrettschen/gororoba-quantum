# Review record: charge offset of the orientation-architecture model (QPU-135)

The owner chose no local reviewer on 2026-11-29. The Advisor reviewed alone, last.

## Findings and dispositions

1. The note said ibm_fez and ibm_marrakesh have no retained run, without a search. Fixed: every `results/live` record that names the pathion kernel map or the orientation was read, and four hold a hardware collection:
   - two N21 orbit runs;
   - one fez run of the parent kernel map, 24 PUBs, whose scheduler residual of 6.9 us per shot per PUB the note now records;
   - the kingston run of the merged case.
2. The budget advice proposed reading scheduled durations from a dry run. A binding dry-run record holds only `target_gate_lower_bound_dt` (17 entries), so that alternative is removed.
3. The note equated +0.029 s with the row's "about 0.02 s". No thread of PR 1043 states a figure, so the note gives the pool row as the source of the 0.02 s.
4. The appended design document is not pinned: its sha256 appears in no record.

## Validation

The plan and scheduled-duration formulas were recomputed on the compute workstation from the four retained `collect.json` files. `scripts/check_markdown_links.py` passes there.
