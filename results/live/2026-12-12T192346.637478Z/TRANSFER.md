# Gram classification on Kingston

The [approved case](../2026-12-12T184146.637291Z/CASE.md) passes on all 15 placements.
The [collector](collect.json) records 35 static circuits at 8,192 shots each.
The 32 science circuits yield 3,932,160 replica outcomes on 60 qubits in one job.
IBM charges 11 seconds against 12 expected. The 416 block uses share 16 labels. The November data inform the criteria
that the case freezes before the December run.

## Checks

The acquisition index binds the raw registers. Each four-bit word contributes one
selector success when its leading two bits equal 00. The 240 raw second moments
and 240 first moments agree with the per-replica collector values. The assignment
pair gives a minimum wire contrast of 0.898315. The isolated gap is 93/8192.
All placement health checks pass. The execution calibration matches the plan.

The [decision function](../../../gororoba_quantum/gram_transfer.py) reads the uncorrected
per-replica summaries. The filtered and unfiltered results coincide. The mean first
moment is 0.496506. The aligned mean is 0.477741 and the misaligned mean is 0.252313.
Four times the difference gives 0.901713 of the ideal contrast. Every replica puts
each pattern on the predicted side of 3/8. Positive margins point toward the predicted
class. The table rounds after the decision.

| Pattern | Family | M by rows | Uses | Aer second moment | First moment | Second moment | Signed margin | Correct replicas | Mean pair covariance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `gt32_e1pe10_x0` | real | `+1 -1 / +1 +1` | 35 | 0.252482 | 0.498291 | 0.255363 | 0.119637 | 15/15 | -0.0002532 |
| `gt32_e1pe10_x1` | real | `-1 -1 / +1 -1` | 35 | 0.254338 | 0.498446 | 0.254663 | 0.120337 | 15/15 | -0.0000046 |
| `gt32_e1pe10_x2` | real | `+1 +1 / +1 -1` | 30 | 0.254663 | 0.493750 | 0.249992 | 0.125008 | 15/15 | +0.0000959 |
| `gt32_e1pe10_x4` | real | `+1 +1 / -1 -1` | 92 | 0.485954 | 0.500366 | 0.482951 | 0.107951 | 15/15 | +0.0001130 |
| `gt32_e1pe10_x5` | real | `-1 +1 / -1 +1` | 92 | 0.486011 | 0.490682 | 0.475952 | 0.100952 | 15/15 | -0.0000582 |
| `gt32_e1pe26_x2` | real | `+1 -1 / -1 +1` | 4 | 0.487394 | 0.491488 | 0.472363 | 0.097363 | 15/15 | -0.0002417 |
| `gt32_e1pe26_x8` | real | `+1 +1 / +1 +1` | 4 | 0.488574 | 0.500724 | 0.481112 | 0.106112 | 15/15 | -0.0002815 |
| `gt32_e1pe17_x2` | real | `+1 -1 / -1 -1` | 60 | 0.251815 | 0.496248 | 0.251709 | 0.123291 | 15/15 | +0.0000435 |
| `gt32_e1pie3_x0` | complex | `+1 -i / +i +1` | 12 | 0.490218 | 0.499219 | 0.480485 | 0.105485 | 15/15 | +0.0002667 |
| `gt32_e1pie3_x1` | complex | `-1 -i / +i -1` | 12 | 0.489893 | 0.495158 | 0.476050 | 0.101050 | 15/15 | -0.0000128 |
| `gt32_e1pie3_x4` | complex | `+1 +i / +i -1` | 22 | 0.485596 | 0.496704 | 0.476978 | 0.101978 | 15/15 | -0.0006129 |
| `gt32_e1pie26_x2` | complex | `+1 -i / -i +1` | 4 | 0.251896 | 0.500057 | 0.255013 | 0.119987 | 15/15 | -0.0000336 |
| `gt32_e1pie26_x8` | complex | `+1 +i / +i +1` | 4 | 0.252604 | 0.497860 | 0.253451 | 0.121549 | 15/15 | -0.0000589 |
| `gt32_e1mie26_x0` | complex | `+1 -i / -i -1` | 2 | 0.488037 | 0.497884 | 0.476042 | 0.101042 | 15/15 | +0.0003017 |
| `gt32_e1pie10_x4` | complex | `+1 +i / -i -1` | 4 | 0.253377 | 0.493319 | 0.248918 | 0.126082 | 15/15 | -0.0001552 |
| `gt32_e1pie10_x5` | complex | `-1 +i / -i +1` | 4 | 0.252417 | 0.493905 | 0.249398 | 0.125602 | 15/15 | +0.0003972 |


## Why the classifier transfers here

The [block construction](../../../gororoba_quantum/pathion_gram_moment_tower.py)
pairs x with x XOR i XOR j for left multiplication by eᵢ + t eⱼ.
In the table a slash separates the two rows of M. For rows (a, tb) and (tc, d),
the four real coefficients are signs. The phase t takes ±1 or ±i.
Each column of M/2 has squared norm 1/2. Their inner product
z = (abt + cd conjugate(t))/4 adds two collinear terms of magnitude 1/4.
The normalized Gram matrix G = M†M/4 therefore has eigenvalues 1/2 ± |z|.
The first moment tr(G)/2 fixes the normalization. The second moment
tr(G²)/2 = 1/4 + |z|² reads 1/4 for cancellation and 1/2 for reinforcement.
The midpoint maximizes the smaller ideal margin. A general phase can erase it.
Rows (1,1) and (1,i) give |z|² = 1/8 and land exactly at 3/8.

Each phase family has 16 raw sign choices. Dividing by the first entry
pairs each matrix with its negative and leaves eight distinct representatives.
Enumerating the normalized tuples reproduces the eight table keys per family.
The determinant ad − t²bc changes its alignment condition when t² changes sign.
An aligned block contributes one kernel dimension. An orthogonal block contributes
zero. For D/2 blocks and N aligned ones the sum of ideal second moments is
D/8 + N/4. Thus each measured pattern with multiplicity w contributes
4w times its probability error to the linear estimate. A threshold crossing
instead changes the integer count by w. The two most frequent patterns each
occur 92 times across the operand list. Together they account for 184 of 416
uses. The weakest pooled pattern occurs four times. Risk by margin and risk by
reuse therefore rank different patterns.

## Derived nullities

The [sign convention](../../../gororoba_quantum/cd_core.py) fixes the multiplicities.
The circuit key removes a common phase from the selector unitary. Each row below
uses those weights on the same 16 measured patterns. The tag starts with dimension.
The infixes p, m, pi and mi encode +1, −1, +i and −i. The integer count agrees
with the ideal count on all 15 placements for each operand. The linear column uses
4 times the weighted sum of pooled second moments minus D/2.

| Operand | Ideal | Threshold count | Linear estimate |
|---|---:|---:|---:|
| `gt32_e1pe10` | 8 | 8 | 7.38236 |
| `gt32_e1pe18` | 12 | 12 | 11.05371 |
| `gt32_e1pe26` | 4 | 4 | 3.82826 |
| `gt32_e1pe17` | 0 | 0 | 0.13581 |
| `gt32_e1me10` | 8 | 8 | 7.42357 |
| `gt32_e1me18` | 12 | 12 | 11.06745 |
| `gt32_e1me26` | 4 | 4 | 3.84199 |
| `gt32_e1me17` | 0 | 0 | 0.03965 |
| `gt64_e1pe34` | 28 | 28 | 25.73861 |
| `gt64_e1me18` | 24 | 24 | 22.10846 |
| `gt64_e1pe2` | 0 | 0 | 0.60150 |
| `gt128_e1pe66` | 60 | 60 | 55.10840 |
| `gt128_e1me10` | 32 | 32 | 29.61497 |
| `gt32_e1pie3` | 16 | 16 | 14.53688 |
| `gt32_e1pie26` | 12 | 12 | 11.01423 |
| `gt32_e1mie26` | 12 | 12 | 11.00674 |
| `gt32_e1pie10` | 8 | 8 | 7.24665 |

For dimension 128 and e₁ + e₆₆ the count recovers 60 while the linear estimate
gives 55.10840. For that operand the 60 aligned blocks contribute −4.931641
to the error and the four misaligned blocks contribute +0.040039. The sum
is −4.891602. Across the 17 rows, nearest-integer rounding of the linear
estimate misses 13 counts. The threshold counts follow from one shared set
of decisions. The rounding comparison is descriptive.

Equal weighting of the 16 library patterns answers a separate question about
class separation. The aligned mean falls 0.022259 below 1/2. The misaligned mean
rises 0.002313 above 1/4. Those terms account for about 91% and 9% of the lost
class separation. The decomposition locates the
loss in the endpoints. Its physical cause remains open. Visibility measures
contrast. Gate fidelity requires a separate experiment.

## Placement and calibration

The [model in the execution record](record.json) gives aligned and misaligned
means of 0.487710 and 0.252949. Hardware reads lower by 0.009968 and 0.000636
using the unrounded inputs. The misaligned mean moves closer to 1/4.
For `gt32_e1pe26_x2` the aligned probability falls 0.015031 below the model.
The smallest pooled margin falls from the predicted 0.110596 to 0.097363.
The closest individual observation belongs to a different pattern,
`gt32_e1pe26_x8` on replica 5 at sites 58, 70, 71 and 72. Its 3,547 successes
clear the 3,072 tie by 475 counts. Wire contrasts span 0.898315 to 0.994873.
Mean first moments by placement span 0.478188 to 0.503845. Replica 14 holds
both minima and passes both screens.

On replica zero the packed and isolated selectors give 2,053 and 2,146 successes
for `gt32_e1pe10_x0`. The absolute gap 0.011353 clears the 0.05 tolerance.
The collector's general packing score uses a different observable. The table
averages sample covariances of the selector indicators over 105 simultaneous
placement pairs per second-moment circuit. Opposite signs can cancel.
The isolated comparison covers one misaligned pattern on one placement.
It leaves packing effects on the aligned endpoint unmeasured. Both diagnostics
leave dependence possible.

The [November Kingston run](../2026-11-29T165013.404827Z/collect.json)
gives 0.471275 and 0.249155 with the same 240 correct decisions. The layouts
share 51 sites and 12 unordered four-site sets. The fresh calibration tests
the selection procedure with substantial site reuse. Time, placement and
calibration remain confounded. The [Fez](../2026-11-29T164815.625191Z/collect.json)
and [Marrakesh](../2026-11-29T164915.521637Z/collect.json) runs extend the earlier
basis comparison. The [research register](../../../docs/state/research_state.json)
records a complex aligned deficit on Fez despite correct classifications.
Here the real and complex aligned means are 0.478094 and 0.477389.
Their descriptive difference of 0.000706 does not establish phase equivalence.

## Allocation and decision

Each science shot returns 15 four-bit words. The 262,144 science repetitions
and 24,576 control repetitions cost [11 settled seconds](raw/dcepuo7amn1s73arumlg/job_metrics.json)
together, about 357,000 science words per billed second. Shared shots and
reused labels limit the independent information. The case supports reuse of
the fixed classifier in this substantially reused region on the later calibration. A precision estimate
of nullity still requires control of endpoint errors. The separate gate-frame
crossover needs its own qualified layout and paired observations.

## Offline decision replay

Run from the repository root in the experiment environment. The replay uses
the collector's unrounded summaries and counts the isolated register directly.
The acquisition audit separately checks every raw register against the collector.

```sh
PYTHON=${PYTHON:-python3}
PYTHONPATH=gororoba_quantum "$PYTHON" - <<'PY'
import json
from pathlib import Path
from gram_transfer import decision

run = Path("results/live/2026-12-12T192346.637478Z")
_, group = json.loads((run / "collect.json").read_text())
rows = group["measured_statistics"]["summary_per_replica"]
record = json.loads((run / "record.json").read_text())
(index, ref, component), = [
    (i, entry, member)
    for i, entry in enumerate(record["execution_pubs"])
    for member in entry["components"] if member["reference"]
]
reference = run / "raw" / group["job_id"] / f"pub_{index:02d}.json"
pub = json.loads(reference.read_text())
if pub["pub_name"] != ref["name"] or pub["pub_index"] != index:
    raise ValueError("reference mismatch")
(register,), = component["registers_by_replica"]
words = pub["registers"][register]["bitstrings"]
if len(words) != record["shots"]:
    raise ValueError("reference exposure mismatch")
print(decision(rows, sum(word.startswith("00") for word in words), len(words)))
PY
```
