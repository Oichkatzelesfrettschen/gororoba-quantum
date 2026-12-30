# Narrow cross-sector family: distinct-pattern census results

Predictions: PREDICTIONS-blind-s19-ccd3-narrow-census.md. The two results below are copied verbatim from the scratch
records; in them census.py is blind_s19_ccd3_narrow_census_exact.py, census2.py is
blind_s19_ccd3_narrow_census_shift.py, full/census.json is blind-s19-ccd3-narrow-census-exact.json and full2/census.json
is blind-s19-ccd3-narrow-census-shift.json.

The scripts that ran had sha256 25f17127ba08f064658c8f234029c0d43e4684502e50ec24a7cacef643f286af (exact) and
0e5dbed25f6d0bbe897f22fdf5ec1f8090299aad52a280d30b5f86a2d68af1ef (shift). The committed scripts are those files after
ruff format and an explicit strict=True on three zip calls over equal-length sequences; their syntax trees equal the
originals' once the strict keyword is dropped. Each script runs as
`python3 SCRIPT QUANTUM_ROOT STRIP_ROOT FAMILY_DIR OUT_DIR [LIMIT]` on a CUDA host, with LIMIT a member count for a pilot.

## Narrow family distinct-pattern census: result (2026-12-22T21:50:32.542Z)

Prediction: PREDICTION.md (written 2026-12-22T21:24Z, before the run). Run: census.py on the build-host RTX 4070 Ti, 1,485.7 s (tracks 1,022.3 s), exit 0. Output: full/census.json.

| Strip | Members tested | Distinct rounded patterns | Fraction |
|---|---|---|---|
| 59-1-4 | 79,629,356 | 77,931,451 | 0.979 |
| 73-1-3 | 79,629,356 | 78,519,796 | 0.986 |
| joint (59, 73) | 79,629,356 | 79,628,791 | 0.99999 |

Both 64-bit hashes give identical counts on each strip. The pilot of 262,144 members gave 0.995 and 0.992.

Verdict: the prediction fails (it predicted a fraction between 0.02 and 0.30), and its stated counter-case holds: the fraction is above 0.5, so a scorer that stacks identical rounded patterns saves at most 2.1 percent of gathers on one strip and nothing in the joint. Mechanism: each track spans 189 bins, and a lattice step of 0.7 px moves the rounded pixel in at least one bin for nearly every neighbor pair. The core 0,7 precedent (0.11) does not carry to this family.

Consequence for the narrow family: exact whole-track deduplication does not buy its scoring a speed-up. The wide family is unmeasured: its free position offsets (position_half 1.0 against 0.0 here), added distance slabs and four strips change exactly the geometry that track reuse depends on, so this fraction does not carry to it. A route that could speed either family is a per-bin decomposition (the score is a sum over bins of gathered values, so members sharing a rounded prefix or a bin segment could share partial sums); it is unmeasured.

## Narrow family census, shift-normalized: result (2026-12-22T22:35:47.630Z)

Prediction: PREDICTION-2.md (written 2026-12-22T21:53Z, before the run). Run: census2.py on the build-host RTX 4070 Ti, GPU memory capped at 0.15 of the card (1.8 GB measured), 1,308.4 s, exit 0. Output: full2/census.json. RESULT.md stays as written; its verdict narrows to exact-track deduplication.

| Strip | Distinct shift-normalized patterns | Fraction | Largest class | Members in classes of 90 or more |
|---|---|---|---|---|
| 59-1-4 | 48,754,919 of 79,629,356 | 0.612 | 107 | 1,550 |
| 73-1-3 | 39,808,723 of 79,629,356 | 0.49993 | 270 | 84,974 |
| joint (59, 73) | 79,628,593 | 0.99999 | - | - |

Class sizes, 59-1-4: 35,281,934 singletons, 7,344,099 of size 2, 4,017,095 of 3-4, 1,713,013 of 5-9, 386,919 of 10-29, 11,843 of 30-89, 16 of 90-299. 73-1-3: 25,497,627; 6,861,384; 4,435,497; 2,293,192; 682,921; 37,358; 744. The two independent hashes give equal distinct counts on both strips; the class sizes come from the first. The
exact census encodes a covered sample as bin * (ny * nx) + y * nx + x with the strip's 1.5-pixel slack, so a sample
rounded to a row or column outside the strip, or to the uncovered marker -1, can alias another sample. An alias only
merges patterns, so each distinct count is a lower bound and the verdict below stands.

Verdict on the prediction: it holds on 59-1-4 (0.612) and fails on 73-1-3 by 0.00007 (0.49993 against the stated 0.5 line). The pilot over the first 262,144 members in lattice order read 0.979 and 0.964, so a contiguous pilot is not a sample of this family: shapes repeat across distant parts of the lattice order.

Verdict on the cost question: shift normalization halves the pattern count per strip, but almost every class is small. A per-pattern correlation image (about 90,000 strip pixels x 189 bins) costs less than gathering its class at 1,001 offsets only for classes of about 90 or more, which hold 0.002 percent (59-1-4) and 0.11 percent (73-1-3) of the members. The joint (59, 73) pattern is unique for all but 763 members. For the narrow family, neither exact-track deduplication (RESULT.md, at most 2.1 percent) nor shift-class correlation images give a material speed-up. The wide family (blind_s19_ccd3_cross_score.py SPACES: position_half 1.0, added slabs, four strips) needs its own census before either route is ruled out for it; a route that could speed either family is unmeasured (per-bin partial sums shared across members, or a lattice coarsened to the rounding scale).
