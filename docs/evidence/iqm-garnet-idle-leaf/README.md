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

The control specified in commit 94b3278a3e01 passes. Held gives 0.00781 before subtracting the wait and
0.00866 after it. Overlap gives 0.00316 and 0.00401, within rounding of 0.00402.
Dividing the reported contrasts by their reported errors gives 9.84 for held and 5.83 for overlap.
The level 2 contrast, 0.00106 +- 0.00055, gives 1.93, and the first-pulse contrast gives 1.80. These ratios use the rounded
numbers from [the analysis](../../../results/iqm/idle_neighbor_analysis.json).
The [case](../../../results/iqm/proposals/idle-neighbor-level2-garnet/CASE.md) requires
a nonpositive level contrast to exclude level 2. The observed value is positive.

Allow an unrestricted gate-specific offset b in this one covariance contrast.
For a fraction f of the nominal level signal, 0.00106 = 0.00328 f + b admits both
(f = 0, b = 0.00106) and (f = 1, b = -0.00222). This algebra says nothing about
the likelihood of either offset or the fit to the joint measurements. The fraction
scales a contrast and has no direct interpretation as a population. The mechanism
remains undecided in the scope of the existing claim
`iqm-garnet-idle-neighbor-waiting-is-enough` in
[the resolved registry](../../state/research_state_resolved.json), which binds both
measurement files and the prediction by digest.

Run in Bash from the repository root with PYTHON set. The offline replay reproduces the
two-job result byte for byte on Python 3.12.16 with NumPy 2.3.5 and on Python 3.14.7 with NumPy 2.5.4.

```bash
set -e
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export GOROROBA_WORKERS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
set -o pipefail
r=results/iqm
sha256sum -c - <<'HASH'
7f6da7cf636c6b27179f3ce57a182a0c699f2b0034928cf9f4512c73e4285311  results/iqm/idle_neighbor_analysis.json
HASH
"$PYTHON" -B -W error scripts/iqm_idle_neighbor_case.py analyze \
  "$r/runs/2026-12-29T064151Z-garnet-idle-neighbor-level2-garnet-neighbor-a" \
  "$r/runs/2026-12-29T064203Z-garnet-idle-neighbor-level2-garnet-neighbor-b" |
  cmp - "$r/idle_neighbor_analysis.json"
"$PYTHON" -B - <<'PY'
from decimal import Decimal as D
from pathlib import Path
import json

q = json.loads(Path("results/iqm/idle_neighbor_analysis.json").read_text(),
               parse_float=D)["stars"]["QB8"]
def difference(t):
    return (q["cells"][t + "-flip"]["suspect"][0]
            - q["cells"][t + "-stay"]["suspect"][0])

for t in ("held", "overlap"):
    x, e = q["pattern"][t]
    raw = difference(t)
    adjusted = raw - difference("wait")
    if not abs(adjusted - x) <= D("0.000025") < abs(raw - x):
        raise ValueError(t)
    print(t, raw, adjusted, x, round(x / e, 2))
for key in ("level 2", "first pulse"):
    x, e = q[key]
    print(key, x, e, round(x / e, 2))
for f in (0, 1):
    print(f, q["level 2"][0] - f * q["level 2 expected"])
PY
```
