# Review reconciliation: fused scorer timing units

Tier T3 (`workspace/review_tier.py`). Readers on 2c2cf519e: agy `gemini-4-neon-low` (A) and Savant on the OpenCode
Go free route (S), from the brief beside this file. Savant could not read the workspace guide outside the worktree and
read the repository guide. Raw reports stay in the ignored `docs/local/reviews/wide-fused-scorer/`.

| Finding | Disposition |
|---|---|
| A1: work-ledger ids in the public results record | survives; 6e121cece names the census record's open items in their place |
| A2: the Kepler failure flag is never reset between calls | survives; 6e121cece zeroes it at each call |
| A3, S2: the convergence check passes NaN, and differs from TorchTracker's batch maximum under NaN | survives as a statement; geometry.cu keeps the per-node test (the stricter one), and 6e121cece states the difference in its header: a non-finite state gives NaN pixels and a rejected admission in both |
| A4, S1: e2e --geometry checks project.cu's tracks, not geometry.cu's | survives; 6e121cece checks the tracks of the kernel it times, the record says the four retained e2e-geometry outputs carry project.cu's check, and 4307eb8fc adds geometry.cu checks on slabs 1, 2, 4 and 5 (prediction 10) |
| A5: the merged unit tracks four strips where sector_scores tracks two | survives; the record states the overstatement (8 to 13 ns, 5 percent) and keeps 229 ns as the conservative side |
| A6: SIP exponents lack a lower bound | survives; 6e121cece bounds them below in both kernels |
| A7, S8: retained JSON lacks a trailing newline | survives; 6e121cece adds it |
| S3: the "floor" is an upper bound on the least cost | survives; the record names it so; the prediction text keeps its bytes |
| S4: the 15-day and 83-percent figures of the prediction 7 correction | survives; a dated note in the prediction record names the superseding projection |
| S5: prediction 2's outcome differs from the retained merged.json | survives; the prediction record's header states that outcomes quote the governed run and gives both sets |
| S6: tests_per_admitted over max(n, 1) | survives; 6e121cece reports null for a box with no admitted member, and the record calls the retained 638,547 unbounded |
| S7: empty seed sets raise IndexError | survives; 6e121cece stops with a message in dense and e2e |
| S9: the track-unit gap explanation omits base-index construction | survives; 6e121cece names it |
| S (unchecked): the 11-column census unit has no retained output | survives as a label; the record says its timing run was scratch and is not retained |
| A, S (unchecked): pre-run times of predictions 1 to 8 rest on the scratch log | survives as a stated limit, already in the prediction record's header; prediction 9 and 10 precede their outcomes in git history |

The owner chose no further reader on 2026-12-23.

## Hosted Codex round

| Finding | Disposition |
|---|---|
| P2: the e2e timer charges sector 59's leave-one-out step to the next tracks interval | survives; 4d0127509 times each step under rest, and the five e2e runs repeated at that commit (prediction 11) move 0.59 us an admitted member from tracks to scoring and leave the serial projection at 3.46e6 s; the record's units and projection come from the reruns |
| P1: the cache-hit inference rests on an unverified bandwidth | survives; 4d0127509 adds the reads unit, which measures scattered 8-byte reads at 4.35e9 a second and sorted ones at 1.69e10 on the same GPU, and the record now compares the kernel's 6.2e11 a second with that measured rate; the unverified figure is gone |

Prediction 10 missed its largest-difference band on slab 1 (2.6e-7 px); an exploratory probe places the maximum about
2e6 px off the strip, and within the strip margin every difference is at most 7.2e-12 px (outcome 10).

Validation at 4307eb8fc: ruff format, ruff check and mypy clean on the script; `ci/seed_provenance.py --check`,
`scripts/check_markdown_links.py`, `ci/local_path_guard.py --staged` and `ci/check_us_spelling.py origin/main` pass.
