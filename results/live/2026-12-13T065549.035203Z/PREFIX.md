# Kingston register transfer

IBM job `dcf43alorb1c738ulo5g` passes the [approved prefix test](../2026-12-13T063559.299454Z/CASE.md).
The [collector](collect.json) records a final charge of 11 seconds against
12 expected. All 17 placements on 68 qubits qualify. The 35 static circuits
each have 8,192 shots. Sixteen second-moment circuits give 272 placement
and pattern combinations. The 32 science circuits yield 4,456,448 four-bit
words. The remaining circuits measure assignment and one isolated control.

## Primary comparison

The first 512 stored words per second-moment register give the following
signed scores. A positive score favors the known binary class. The
[original, agreement and vote rules](../../../docs/evidence/gram-register/README.md)
use different scales, so the minima have meaning within their own columns.

| Statistic | Original | Agreement | Vote |
|---|---:|---:|---:|
| Wrong | 0 | 0 | 0 |
| Tied | 0 | 0 | 0 |
| Minimum signed score | 184 | 268 | 146 |

The 4,352 disjoint batches of 512 words also have zero failures for every
rule. The first batch contributes to that count. The rules tie on these
decisions. A standalone short job could have a different distribution.
The batches share sites, calibration and circuit, and the shot order
does not establish a time series.

## Health and secondary predictions

All 35 circuit records retain the placement calibration through execution.
Minimum assignment contrast is 0.858765. The absolute packed versus isolated
selector gap on placement zero is 18/8192. The full reference passes.
Mean first moment is 0.497089. The aligned and misaligned second moments
are 0.477623 and 0.252543. Four times their unrounded difference is 0.900319.
The smallest pooled margin is 0.097635 on `gt32_e1pe10_x5_p2`.

| Mask | Aligned mean | Positive sites | Misaligned mean | Positive sites |
|---|---:|---:|---:|---:|
| 5 | +0.005635 | 15/17 | −0.000144 | 9/17 |
| 9 | +0.006647 | 14/17 | +0.000587 | 8/17 |

Both aligned means retain their predicted positive signs. Packed minus
isolated counts for masks 12 and 15 are +24 and +52 on the one misaligned
reference. Physical attribution still needs matched isolation of both
classes. The [phase analysis](../../../docs/evidence/gram-phase-controls/README.md)
shows why the signed classification leaves continuous phases open.

## Exploratory reconstruction

Across the 17 operands the linear estimate misses 13 rounded nullities.
The normalized estimate misses zero. Mean absolute errors are 1.247162
and 0.025847 respectively. The largest normalized error is 0.111077.
The operands reuse the same patterns. The result concerns pooled signed
endpoints and supplies no general interior calibration.

## Reproduction

Run from the repository root. The [reader](../../../gororoba_quantum/gram_archive.py)
checks the [acquisition index](raw/dcf43alorb1c738ulo5g/acquisition-index.json)
and raw joins. The full reference checks the empty exclusion list. A direct
count from four-character words independently agrees on the prefix totals
and both class spectra at masks 5 and 9.

```sh
PYTHON=${PYTHON:-python3}
PYTHONPATH=gororoba_quantum "$PYTHON" -Werror - <<'PY'
from fractions import Fraction
from pathlib import Path
import gram_archive
import gram_controls
a = gram_archive.read(Path("results/live/2026-12-13T065549.035203Z"))
report = gram_archive.analyze(a, [], [512], False)
print(report["original_status"])
print(gram_controls.summarize(a, []))
for key in ("linear", "normalized"):
    errors = [abs(Fraction(v[key]) - v["ideal"]) for v in report["operands"].values()]
    print(key, sum(e >= Fraction(1, 2) for e in errors), float(sum(errors) / len(errors)), float(max(errors)))
PY
```
