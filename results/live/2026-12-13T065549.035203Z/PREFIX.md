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

Across all 2,228,224 second-moment words, the vote abstains on
1,114,051 data-reference matches. Of those, 76,040 have unequal selectors,
a combination forbidden by both ideal endpoint laws. The decision scores
therefore conceal departures from the ideal distributions.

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

### Placement controls

Each mask column gives the signed parity sum over eight patterns and
8,192 shots per pattern. Divide by 65,536 for the site mean. A denotes
aligned patterns and M denotes misaligned patterns. Each wire column
gives assignment contrast times 8,192 in register order. All sites qualify.

| Site | A5 | A9 | M5 | M9 | Wire 0 | Wire 1 | Wire 2 | Wire 3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 328 | 478 | 66 | 756 | 8025 | 8098 | 8138 | 8041 |
| 1 | 814 | 830 | -712 | 0 | 8067 | 8107 | 7931 | 8083 |
| 2 | 178 | 182 | -214 | 164 | 8132 | 8124 | 8094 | 8092 |
| 3 | 652 | 638 | -50 | -110 | 8092 | 7928 | 7812 | 7904 |
| 4 | 32 | 242 | 118 | -252 | 7585 | 8037 | 7878 | 8087 |
| 5 | -196 | -200 | -32 | 204 | 8013 | 8093 | 7991 | 7908 |
| 6 | 280 | 442 | 596 | 82 | 7837 | 8091 | 7615 | 8076 |
| 7 | 328 | 668 | -42 | 302 | 7809 | 7035 | 7976 | 7907 |
| 8 | 438 | 542 | 148 | -100 | 7945 | 8106 | 8076 | 7875 |
| 9 | -60 | -18 | 190 | 296 | 8107 | 8081 | 8074 | 8047 |
| 10 | 758 | 724 | 132 | -254 | 8083 | 8094 | 8033 | 8106 |
| 11 | 210 | 262 | -20 | -192 | 8035 | 7947 | 7940 | 8044 |
| 12 | 916 | 950 | 54 | -500 | 8092 | 8115 | 7939 | 8036 |
| 13 | 316 | 284 | 68 | -68 | 8023 | 8091 | 8069 | 7840 |
| 14 | 16 | -2 | -54 | 176 | 7982 | 7997 | 8088 | 7782 |
| 15 | 500 | 670 | -512 | 278 | 8131 | 8066 | 7886 | 7906 |
| 16 | 768 | 714 | 104 | -128 | 7869 | 7368 | 7745 | 7549 |

The packed minus isolated spectrum in mask order 0 through 15 is
`0, 82, 254, 40, -138, 20, 104, 94, 42, 132, 52, -82, 24, 182, 54, 52`.

The [review](../../../docs/archive/reviews/gram-prefix-acquisition/record.md)
distinguishes operand family from alignment. Both the real and complex
families contain four aligned and four misaligned patterns. The planning
exclusions apply to physical qubit numbers.

## Exploratory pattern sensitivity

The earlier four jobs select masks 5 and 9. The new job tests their
prespecified mean signs. A separate sensitivity check changes the pattern
weights after observing the results. Each row sums 17 placements at
8,192 shots each. The alignment label comes from the block determinant.

| Aligned pattern | Mask 5 | Mask 9 |
|---|---:|---:|
| gt32_e1pe10_x4_p2 | 3060 | 3466 |
| gt32_e1pe10_x5_p2 | −3976 | −4108 |
| gt32_e1pe26_x2_p2 | −3884 | −4214 |
| gt32_e1pe26_x8_p2 | 3824 | 4324 |
| gt32_e1pie3_x0_p2 | 3432 | 3838 |
| gt32_e1pie3_x1_p2 | 3604 | 3900 |
| gt32_e1pie3_x4_p2 | 4168 | 4398 |
| gt32_e1mie26_x0_p2 | −3950 | −4198 |
| Total | 6278 | 7406 |

Dropping any one pattern leaves sums of at least 2110 and 3008. Dropping
both gt32_e1pie3_x4_p2 and gt32_e1pe26_x8_p2 leaves −1714 and −1316.
The fixed eight-pattern average transfers. Generalization to another
pattern mix stays open.

The two masks share the data bit. Their parity signs multiply to selector
parity because 5 XOR 9 equals 12. Thus every word with equal selectors
contributes identical signs to both columns. Only selector disagreements
contribute to their difference. The two positive means share evidence.
Matched isolated and packed measurements by pattern can test whether
packing changes the sign structure.

## Exploratory reconstruction

For each pooled pattern the linear term is 4P(00) − 1. The normalized
term is W[12] / (W[12] + W[15]), where W sums parity signs over the
selected wires. Both estimates sum terms with the same block multiplicities.
The smallest pooled denominator is 115,006 for 139,264 words.
The fixed 3/8 decision also reconstructs every endpoint count because
it classifies every pooled block correctly. A rounding miss means an absolute error of at least one half.

Across the 17 operands the linear estimate misses 13 rounded nullities.
The normalized estimate misses zero. Mean absolute errors are 1.247162
and 0.025847 respectively. The largest normalized error is 0.111077.
Each operand reuses the
[pattern library](../../../gororoba_quantum/gram_archive.py). Blocks of
larger operands map to the same measured four-qubit circuits up to a
global phase. The 17 estimates share data. The result concerns pooled signed
endpoints and supplies no general interior calibration.

## Reproduction

Run from the repository root. The [reader](../../../gororoba_quantum/gram_archive.py)
checks the [acquisition index](raw/dcf43alorb1c738ulo5g/acquisition-index.json)
and raw joins. The full reference checks the empty exclusion list. A direct
count from four-character words independently agrees on the prefix totals
and both class spectra at masks 5 and 9. The loop checks all 13,056
batch scores against direct bit comparisons. The word order is selector 3,
selector 2, reference, data.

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
import json
from gram_decoder import decode_words, require
import pathion_gram_moment_tower as tower

root = Path("results/live/2026-12-13T065549.035203Z")
pubs = json.loads((root / "record.json").read_bytes())["execution_pubs"]
labels = {b.name + "_p2": tower.aligned(b) for b in tower.basis_blocks()}
sites = range(len(a.layouts))
seen, margins, aligned = set(), [], []
abstentions = forbidden = 0
denominators = []
for index, pub in enumerate(pubs):
    component, = pub["components"]
    key = component["member"]
    if key not in labels:
        continue
    raw = root / "raw" / a.job / f"pub_{index:02d}.json"
    registers = json.loads(raw.read_bytes())["registers"]
    sums = [0, 0]
    denominator = 0
    for i, (name,) in enumerate(component["registers_by_replica"]):
        require((key, i) not in seen, "duplicate cell")
        seen.add((key, i))
        words = registers[name]["bitstrings"]
        full = decode_words(words)
        denominator += full.spectrum[12] + full.spectrum[15]
        abstentions += full.abstentions
        forbidden += full.forbidden
        for j in range(0, a.shots, 512):
            batch = words[j:j+512]
            scores = (
                8 * sum(w[:2] == "00" for w in batch) - 3 * len(batch),
                4 * sum(w[0] == w[1] for w in batch) - 3 * len(batch),
                sum(1 if w[0] == w[1] else -1 for w in batch if w[2] != w[3]),
            )
            require(scores == decode_words(batch).scores, "score disagreement")
            if j == 0:
                margins.append([v if labels[key] else -v for v in scores])
        for k, selector in enumerate((1, 0)):
            sums[k] += sum(1 if w[selector] == w[3] else -1 for w in words)
    denominators.append(denominator)
    print(key, labels[key], sums)
    if labels[key]:
        aligned.append(sums)
require(seen == {(key, i) for key in labels for i in sites}, "missing cell")
print(len(seen), [min(column) for column in zip(*margins)])
print("Minimum sum after dropping one aligned pattern",
      [sum(column) - max(column) for column in zip(*aligned)])
print("Minimum sum after dropping two aligned patterns",
      [sum(sorted(column)[:-2]) for column in zip(*aligned)])
print(abstentions, forbidden, min(denominators))
require(report["original_status"] == "pass", "full reference")
PY
```
