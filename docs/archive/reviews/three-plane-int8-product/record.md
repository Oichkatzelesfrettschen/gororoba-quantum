# Review record: three-plane INT8 modular product

Change: `gororoba_quantum/modular_echelon_gpu.py`, its tests, `scripts/bench_three_plane_product.py` and
`docs/evidence/a5-exceptional-fibers/memory-bounded/gpu-three-plane-product/`. Tier T3 (`workspace/review_tier.py`:
361 changed lines; exact numerics).

## The pair (head 0aa520643)

One brief with eight claims (digit range, accumulator bound, combine, inheritance, guard, records, tests, no private
fact). Readers: agy on gemini-4-neon-low, and opencode `muse-ember-1.1-free` (Zen free) through
`workspace/opencode-redteam.sh`. Both confirmed claims 1 to 5 and 8 with derivations: digits in [-127, 127] for
|v| <= 16,256, accumulators at most 65,536 x 127^2 < 2^30, combine intermediates below 2^31, every inherited product
through the overridden `mm`, and the guard before any device work.

| Reader | Finding | Disposition |
|---|---|---|
| agy | The receipts never reached the commit (`*.log` is ignored), so the `receipts/` link was broken | survives: renamed to `.txt` and committed, 3407560ba |
| agy, opencode | The extreme operands reach the largest \|h\| but not the largest \|l\| or \|s\| at p = 32,507 | survives: `_extreme_residues` takes, for each plane, the residue of largest digit magnitude, 3407560ba |
| agy | The test and bench seeds reused draw values without allocation rows | survives: indices 3 to 5 of draw-2026-12-20T224850Z, allocated in `docs/evidence/qrng_seeds/allocations.json`; the bench seed goes through `qrng_seeds.add_seed_argument`, 3407560ba |
| opencode | The bench allocates and compiles before the guard can refuse a prime | survives: the bench calls `check_three_plane_modulus` first; p = 32,531 now raises before any allocation, 3407560ba |
| opencode | The digit test checks only the numpy mirror, never `split3_k` | survives: `test_split_kernel_matches_digits_on_every_residue` compares the kernel with the mirror on every residue of each prime, 3407560ba |
| opencode | The bench's equality check compares two device routes, not an exact oracle | boundary: exactness rests on the tests; the field now reads `equal_to_four_product` |
| opencode | `rref_gpu` and `Echelon` in the pinned module still construct `DeviceArithmetic` | boundary: the pinned module keeps its bytes; the fiber-rank successor chooses the three-plane class |
| opencode | Commit order of the prediction is unverified in-tree (its shell was denied) | refuted: `git log` orders c192e7d1b (PREDICTION.md) before every run commit, as agy read |
| (self) | mypy: `get` returned the parent type, so the test's `_split3` call failed the type check | fixed: a typed `DeviceArithmetic3.get`, 8d6636e7e |

After the fixes: 52 device tests pass, pinned ruff and mypy pass on the three files, and seven replicate bench runs
widened the measured ratio to 1.262 to 1.375 with the GPU clock (README, "Replicates"), which corrected the README's
mechanism sentence.

Owner, 2026-12-21 (question tool): no further reader. The Advisor, last, found nothing blocking: proceed to the hosted
Codex round, and the owner decides the merge. The stacked phase-two pull request retargets to main by hand after this
one merges.

Hosted Codex round (one, on 7b6407050): one finding. The tests fed their generators the allocated seeds plus offsets
(`SEEDS[0] + k`, `SEEDS[1] + p`), values no draw allocates. Survives: each generator now takes its allocated value
itself, 906a2faef; the device suite passes at that head (28 passed on an RTX 4070 Ti).
