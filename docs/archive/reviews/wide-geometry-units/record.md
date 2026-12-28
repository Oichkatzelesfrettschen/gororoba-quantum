# Review record: wide geometry units (PR 1416, tier T3)

Readers, in order: agy on gemini-4-neon-high on head 300929291 (exit 5: the tree check saw branch tracking entries that a
concurrent worktree creation wrote; agy changed no file), then opencode auto-t3 on head 2cf201465, answered by
opencode-go/deepseek-v4.1-flash#high. Raw reports stay in the ignored review directory.

## First reader (agy)

| Finding | Disposition |
|---|---|
| 1. Row interval cancellation at tangency, `qa == 0`, `gen_row == 0` | survives: interval stage padded by 1e-9 (c8b2eed8f); test `RowIntervalsNearTangent` fails with the padding removed |
| 2. float32 NaN or overflow unflagged in admission; coordinates past 2^23 in track mode | survives: non-finite distances flag the member (c8b2eed8f); `test_an_overflowing_distance_reruns_in_float64` sets one reference coordinate to 1e20 px and fails on the kernel of 300929291 |
| 3. Non-atomic `flag[m] = 1` | survives: `atomicOr` (c8b2eed8f) |
| 4. The 8-bit and fp8 rows hold every output resident | survives: both rows drop each output (c8b2eed8f); the RTX 4090 U5 run is void in the record |
| 5. Twelve listed divisions against 13 seeds | survives: record corrected (2cf201465) |
| 6. The register account of the gather occupancy | survives: 130 registers a thread read from the build, retained in blind-s19-ccd3-wide-gather-resource-usage.txt |
| 7. U2 timings not stationary; reference dtype | survives: U1 baseline added beside U2's speedups; the reference reads as cast to float32 |
| 8. Guard test cannot fail | survives: guard test added (c8b2eed8f), then corrected to the float32 band (aa3fe10c5) |
| 9. Degenerate branches untested | survives: `RowIntervalsBounds` covers `qa == 0` and `gen_row == 0` against a scan; sign-flip mutants of both clauses fail it |
| 10. U1 and U4 summarized as met | survives: both read as partly met |

## Second reader (opencode auto-t3)

| Finding | Disposition |
|---|---|
| 1. Tile pass unpadded drops cells on the cube face | survives: confirmed by the reader's CPU case; tile bounds padded; `test_a_tile_on_the_cube_face_keeps_its_cells` fails with them unpadded |
| 2. 2^22 coordinate check only in track mode | survives: both modes now flag a coordinate at or past guard times 2^21 px (20,971 px at g = 0.01), where the float32 spacing reaches a quarter of the guard; a fixed 2^22 bound let the spacing exceed the guard from 2^17 px |
| 3. Guard test asserts the float64 band | survives, already fixed at aa3fe10c5 after the test failed on the build host: it now bounds the float32 error by half the guard and checks the inner half band |
| 4. "float32 error under 0.003 px" stated without the track-mode breach | survives: the record scopes the bound to admission and points at the track-mode strip |
| 5. U5 void cause unsupported, "needs an uncommitted variant" | partly refuted: the 120-output list is committed at 300929291 (`[torch._int_mm(ai, bi) for _ in range(int8_reps)]`); the paging account is now labeled a hypothesis |
| 6. "under 0.3 percent" against a recorded 0.3 | survives: "at or under" |
| 7. Register count not retained | survives: retained as blind-s19-ccd3-wide-gather-resource-usage.txt; the 82-register figure already reads as a hypothesis |
| 8. Reciprocal multiply not IEEE-identical to division | boundary: the record scopes zero rounding changes to slabs 1 and 3; the SASS seed count (36 to 13) shows the folding |
| 9. Degenerate branches and tile bound untested | survives for the tile bound and the clause signs: `RowIntervalsBounds` fails the unpadded tile and sign-flip mutants of the `qa == 0` and `gen_row == 0` clauses. A deletion of either clause is an equivalent mutant: the clauses only prune rows whose cells the exact single-cell filter rejects anyway, so deletion changes the candidate count and never the output |
| 10. `run_guarded` fails on a numpy `P` | survives: rows index a numpy `P` through a host index |

Validation after the last edit: `python3 -m pytest -q tests/test_tess_blind_s19_ccd3_wide_member_count.py` on the build
host's RTX 4070 Ti, 11 passed.
