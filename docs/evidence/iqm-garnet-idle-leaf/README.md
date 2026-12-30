# A leaf that no gate touches goes wrong with the center of its star

**After gates of QB8 with QB13, QB8 and the untouched leaf QB9 read wrong together when QB8 should end in 0, and hardly when it should end in 1.** The gap is 0.0044 ± 0.0006 over six cells of 1 to 16 gates and 0.0001 without gates. Exploratory: the cells were read after one of them had shown the gap ([level 2 by end](../iqm-garnet-level2-by-end/README.md)).

The shots are those of the [job of 2026-12-28](../../../results/iqm/runs/2026-12-28T045422Z-garnet-loss-by-setting-garnet-settings). `idle_leaf.py` gives `result.json`. The gap is the covariance of the two errors at end 0 less that at end 1. The untouched leaves get no pulse between the gates.

| Center and untouched leaf | Gap after gates | Cells above 0 | Gap without gates |
|---|---:|---:|---:|
| QB8 with QB9 | 0.0044 ± 0.0006 | 6 of 6 | 0.0001 |
| QB8 with QB3 | 0.0015 ± 0.0003 | 5 of 6 | 0.0004 |
| QB16 with QB20 | 0.0024 ± 0.0004 | 6 of 6 | 0.0017 |
| QB16 with QB17 | −0.0001 ± 0.0001 | 2 of 6 | 0.0004 |

Errors are the spread between the cells. For QB16 with QB20 the trains without gates scatter as much as the gap, from one of them, so it is weaker.

- **The leaves did not wait.** The circuits hold no barrier, and the chip plays each pulse as early as it can. So the half turn that brings an untouched leaf back to 0 ran during the first gate, and the leaf stood in 0 for the rest. Its errors show it: QB9 reads wrong in 0.012 to 0.016 of the shots after 1 to 16 gates, and in 0.018 and 0.047 after 4 and 16 waits that held it in 1. An outside reader found this.
- **One gate does as much as sixteen**, as it would if the pulse on the leaf during the first gate did it.
- **One leaf of each star stands out**, so the cause is not common to all neighbors.

Two mechanisms give the gap: the center sits in level 2 while the leaf fell to 0, or the last pulse of the center fails when the leaf fell. The shots do not part them. The [case](../../../results/iqm/proposals/idle-neighbor-level2-garnet/CASE.md) does.

**Tested on 2026-12-29:** the pattern recurs on QB8 and is larger when QB9 stays in 1 through the gate ([result](../../../results/iqm/proposals/idle-neighbor-level2-garnet/RESULT.md)).

## Retrospective sensitivity of the level contrast

The published two-job result and its rounded contrasts were known before this analysis.
Only the following arithmetic control is prospective. Subtracting the wait flip-minus-stay
covariance from the held and overlap differences in the rounded cells should recover each
reported pattern within 0.000025 (five half-units in the last place). Omitting the wait
should fail that bound in both cases. If either check fails, withhold the control.
