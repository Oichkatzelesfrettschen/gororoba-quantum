# A waiting neighbor is enough, and more than a pulse on it

Two Garnet jobs of 2026-12-29 (06:41Z and 06:42Z, 96 circuits of 5,000 shots each, 6 s and 3 credits each), read together once by the rule of [the case](CASE.md). Calibration set e8bdd568. Reading: `results/iqm/idle_neighbor_analysis.json`.

**QB8 with QB9: "a waiting leaf; undecided".** The prediction said the pulse on the leaf during the gate, and level 2. Its first half is refuted. Its second half stays open.

C is the covariance of the two errors: the share of the shots with both wrong less the product of their two shares. The values below are differences of covariances and no shares of the shots. (The case calls the retained 0.0044 a share; it is such a covariance too.)

| Pattern, C(flip) − C(stay) less its value after a wait | QB8 with QB9 | QB16 with QB20 |
|---|---:|---:|
| early: leaf turned back during the gate, center read at once | 0.0049 ± 0.0007 | -0.0001 ± 0.0007 |
| overlap: the same, center read later | 0.0040 ± 0.0007 | 0.0013 ± 0.0006 |
| held: leaf in 1 through the gate | **0.0087 ± 0.0009** | 0.0003 ± 0.0007 |

- **Timing.** The pattern recurs in all three timings of QB8. It is larger with the leaf held in 1, by 0.0046 ± 0.0008. That comparison was not in the rule and is exploratory.
- **As plain shares.** The share of the shots with QB8 and QB9 both wrong, flip less stay and less the same after a wait, is 0.0029 (early), 0.0040 (overlap) and 0.0106 (held). Before the wait is taken off, held gives 0.0117. The order overlap below held is the same; these shares were computed after the verdict.
- **What it suggests.** The leaf in 1 beside the gate is the condition, and turning it back early shortens the time in which it acts. To be tested: whether a leaf that waits in 0 or is echoed removes the errors.
- **Mechanism.** The level contrast is 0.0011 ± 0.0006 where a center in level 2 would give 0.0033. The first-pulse contrast is 0.0013 ± 0.0007 where level 2 gives 0. Neither stands 3 errors from 0. Level 2 alone does not explain the pattern well: the level contrast lies 0.0022 ± 0.0008 below it. Read alone, the first job gives level 2 (0.0022 ± 0.0007, first pulse -0.0004 ± 0.0009) and the second does not (-0.0001 ± 0.0008, first pulse 0.0030 ± 0.0010). The timing is the same in both.
- **QB16.** No timing reaches 3 errors. The smaller pattern of 2026-12-28 is neither confirmed nor refused.
- **Checks.** The turn 12 moves 0.89 of level 1 on QB8 and 0.98 on QB16, above the limit of 0.65. Level 2 reads 1 in 0.77 and 0.85. The scatter between circuits is 1.10 and 1.16 times that of the shots.

For a compiler: a neighbor of QB8 that has to wait during a gate is better kept in 0. This rests on one pair of one chip.
