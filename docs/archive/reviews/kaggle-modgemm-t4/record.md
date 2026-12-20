# Review record: Kaggle T4 exact mod-p GEMM backends

Change: the `kaggle_modes.py` driver, the T4 case and outcome under
`docs/evidence/a5-exceptional-fibers/memory-bounded/w8-nm-d4-n12-v17-blocked/modgemm-bench/kaggle-t4/`,
and the retained run `results/kaggle/2026-12-20T061711Z-modgemm-t4-20261220/`. Tier T3 (`workspace/review_tier.py`:
spend and over 300 lines through the retained run).

## Before the push (driver and case, head f9f1d662f)

| Reader | Finding | Disposition |
|---|---|---|
| agy, gemini-4-neon-low | The budget could exceed the push's 7,200 s timeout | survives: the budget is 5,400 s, fixed in e910c67c7 |
| agy, gemini-4-neon-low | `modes.json` written before its directory exists | survives: `mkdir` precedes the first write, fixed in e910c67c7 |
| Advisor | Add a smoke pass that gates the full pass | survives: fixed in f9f1d662f |
| Advisor | The bench's A1-A3 verdicts assume 32 threads | survives: CASE.md states they do not apply on 4 threads |
| Advisor | Cite the T4 Gram record and compare input digests across hosts | survives: both in CASE.md |
| Advisor | The image's torch may lack the int8 path | refuted: the image carries torch 2.11.0+cu130, and the workstation smoke ran each backend |

## After the run (outcome, head 72b051104)

One brief with six claims (prediction precedes the run, every number matches the records, each verdict follows from its
stated range, cross-host digests, the `DeviceArithmetic` ratios, no private fact). Readers: agy on
gemini-4-neon-low, and the free opencode route, where `nemotron-3.5-lightning-free` answered and the other free rows
returned their free limit.

| Reader | Result |
|---|---|
| agy, gemini-4-neon-low | 0 blockers, 0 minors; all six claims held, with each number and digest checked against the records |
| opencode nemotron-3.5-lightning-free | no finding; claims held |

Session counsel reviews last, before the hosted Codex round.
