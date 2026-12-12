# Shear obstruction and bounded export

Use the [recorded predictions](slice-predictions.md) and the retained
inputs at p = 32009 and r = 10754 in global dp order.

## X− to N−

Replace t1 by t1 − t9 to align the repeated t1 + t9. Fix every other
variable. The inverse sends t1 to t1 + t9. Singular checks both
compositions on each of the twelve generators of J. Setting
t4 = t5 = t6 = t7 = 0 then kills the first eleven generators and
sends the last to g = t1² t9² − 2 t1² t9 − t2².

A grading by positive variable weights descends through this coordinate
quotient. The image of a graded ideal would be graded. In a polynomial
domain the highest and lowest weights each add under multiplication,
since the extreme components multiply without cancellation. If g has
positive weight spread, every nonzero multiple does too. A graded
principal ideal (g) would contain each homogeneous component of g,
which rules out positive spread. But the three terms require
2w1 + 2w9 = 2w1 + w9 = 2w2, forcing w9 = 0. Thus the adapted ideal
itself fails this test. The weighted timing has no admissible weights
here. Other coordinate changes and E8-bar remain open.

## E8-bar to VB

For J + m¹⁵ use Singular 4.4.1 slimgb with redSB. Each direct run
sets degBound to zero. Each bounded run uses 15, sorts the output
and passes those polynomials to a fresh process with bound zero.
The certificate tests stability. The independent direct runs check
against the original ideal, since stability alone cannot exclude a
missing generator. The wall clock covers process launch, parsing,
computation, sorted export and reading the output. Shared load varies
across runs. Only the two order-reversed pairs measure the saving.

| Order | Direct seconds | Bounded | Certificate | Combined | Saving |
|---|---:|---:|---:|---:|---:|
| Direct first | 448.627 | 189.777 | 3.171 | 192.948 | 255.679 |
| Direct last | 187.272 | 178.693 | 3.295 | 181.988 | 5.284 |

All six outputs match byte for byte at 1,797 polynomials and 1,450,877
bytes. [Stage records](slice-times.json) give SHA-256 and nanoseconds.
Both pairs save time, refuting the timing prediction. The two direct
times differ by more than the larger saving. With this spread and
one germ, the evidence supports neither a general speedup nor a change
of engine. The bounded route stays experimental.

Run `python3 slice_certificate.py --projection` here for the coordinate
checks, changed-shear control and N = 6 non-reduced comparison at
bound one against unbounded. The last two controls must differ from
their references. Use `--check slice-times.json` to validate stage
order, positive clocks, size, digest and equality flags and compute
both differences. This check tests damaged records too. Only
`--out NEW.json` repeats the six expensive stages. The earlier
N = 9 through 13 records remain independent of these measurements.
