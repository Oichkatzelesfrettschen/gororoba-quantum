# Review reconciliation: the 8-bit integer clock sweep on the RTX 4070 Ti

Tier T3 (`workspace/review_tier.py`). The brief beside this file is the one of the third pass. Raw reports stay in the
ignored `local/reviews/int8-clock-sweep/`.

Readers, in order:
- A: agy `gemini-4-neon-high` on d3b27a49d.
- B: agy `gemini-4-neon-high` on b6525e95e. The runner reported exit 5 for A and for B, from a branch-tracking entry
  written to the shared git config during each run; the writer is not identified. Both reports are complete.
- V: the Advisor on ebe8d7b05.
- D: `opencode-go/deepseek-v4.1-flash#high` on 0d71e20d2.

| Finding | Disposition |
|---|---|
| A1: the EXIT trap catches no signal, and a hung `ncu` holds the lock | Fixed in b6525e95e, with B1 and D2 |
| A2: two FP16 ratios come from rounded rates | Fixed in b6525e95e; the table is generated from the JSON |
| A3: the column headed 463 divides by 463.3 | Fixed in b6525e95e |
| A4: bounds chosen after the runs are unlabeled, and the failed 2 percent control is not stated | Fixed in b6525e95e |
| A5: the 0.7 and 3.1 percent bounds lie below the exact values | Fixed in b6525e95e: 0.74 and 3.11 |
| A6: `SM Frequency` tracks the lock, so the L2-ratio criteria can be scored | Fixed in b6525e95e, with V2 |
| A, note: the 2,835 MHz reading after the sweep is not in the JSON | Fixed in b6525e95e: `after_reset`, copied from the job log |
| B1: a `timeout` outside `sudo` may be unable to signal the root-owned `ncu` | Fixed in ebe8d7b05: the timeout runs inside `sudo`; not tested |
| B2: `SM Frequency` departs from the lock by up to 10 MHz, not 6 | Fixed in ebe8d7b05 |
| B3: the FP16 bound of 0.69 percent lies below 0.690165 | Fixed in ebe8d7b05: 0.70 |
| V1: the merge route of an earlier pull request does not cover this one | The owner chose the full T3 chain, 2026-12-25 |
| V2: choosing `SM Frequency` for the ratio is a choice made after the runs | Fixed in 0d71e20d2: labeled, and both clocks scored |
| V3: the pull-request body carries a stale FP16 bound | Fixed in the body |
| V4: the committed script is not the copy that ran, and its signal paths are untested | Fixed in 0d71e20d2: stated, with a stub test |
| V5: the address search over the JSON was too narrow | Checked over the whole diff, with a control the pattern matches: no address, home path or host name |
| D1: the L2-only floor fails under the cycle counter | Fixed in 42591eac2: recomputed, 3 of 12 launches from 2,000 MHz up; the argument is scoped to `SM Frequency` |
| D2: QUIT, ABRT and PIPE end the script without the reset | Fixed in 42591eac2. Reproduced under dash at 0d71e20d2. Under bash the clock is reset there too: the EXIT trap runs on ABRT and PIPE, and QUIT does not end the script |
| D3: the Result list repeats readings made after the runs without a label | Fixed in 42591eac2 |
| D4: the launch difference is 329 MHz, not 330 | Fixed in 42591eac2 |

Signal test at 42591eac2, with stub `sudo`, `nvidia-smi` and `python3`: HUP, INT, QUIT, ABRT, PIPE and TERM each end in
`nvidia-smi -rgc` under bash and dash. Known-bad control: the script at d3b27a49d leaves the clock locked on all six
under dash.
The copy that ran differs from d3b27a49d in its header comment and its askpass path alone, and gives the same six results
under dash.

## Last reviewer

The Advisor read a81e4f5a3 with every finding above and asked for these changes; the commit that adds this section makes
them.

| Finding | Disposition |
|---|---|
| The dash control ran on d3b27a49d, not on the copy that ran | Settled by running it on that copy: the clock stays locked on all six signals |
| D2 misstates how bash treats QUIT | Fixed in the D2 row |
| The counter behind `SM Frequency` is not named | Fixed: `gpc__cycles_elapsed.avg.per_second`, checked against elapsed cycles over duration at 16 launches |
| The sweep does not settle what limits the kernel | Boundary: the per-step verdict is split and the falling DRAM bytes are unexplained, so the question stays open |
| The pull-request body predates the third pass | Fixed in the body |

## Hosted Codex round

One round on f88ce4206, requested 2026-12-25T02:25:40Z: a clean result at 02:31:05Z, with no inline finding.
