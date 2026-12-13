# Gram decoding from complete four-bit registers

The [offline replay](../../../scripts/gram_register.py) compares three rules on
the same recorded words. The [manifest](runs.json) names four jobs and records the
[November exclusion](../../../results/live/2026-11-29T063605.864320Z/CASE-approval.md)
of Marrakesh replica 11. The [December decision](../../../results/live/2026-12-12T192346.637478Z/TRANSFER.md)
still uses the original rule and all 15 replicas. Alternative analyses use
previously visible outcomes. They remain exploratory.

## What the circuit measures

The [circuit](../../../gororoba_quantum/pathion_gram_moment_tower.py) measures
selector 3, selector 2, reference and data in left-to-right word order.
Let A be the diagonal sign matrix and B the antidiagonal sign matrix times
a phase t in {1, −1, i, −i}. Put U = A†B. Selector signs s and r produce
the operator (A† + rB†)(A + sB)/4 = ((1 + rs)I + sU + rU†)/4 on half
a Bell pair. Each selector contributes a factor 1/2. Alignment gives
U† = U and opposite signs cancel. Misalignment gives U† = −U and opposite
signs apply an antidiagonal matrix, reversing data-reference agreement.

Let n denote the total word count in the histogram under analysis.
For a pooled histogram n includes every eligible placement.
Write S for selector parity, D for data-reference parity and H = SD for
four-wire parity. Each parity is +1 for an even number of ones and −1
otherwise. The two ideal word probabilities are (1 + S)/16 and (1 + H)/16.
Their common support carries half the mass. The [finite test](../../../tests/gororoba_quantum/test_gram_decoder.py)
checks all 64 choices of phase and four signs. The labels also follow directly
from the classical determinant.

| Rule | Signed count for n words | Mechanism |
|---|---|---|
| Original | 8 count(00 on selectors) − 3n | Compare the original moment with 3/8 |
| Agreement | 2 sum S − n | Compare selector agreement with 3/4 |
| Vote | sum (S − H)/2 | Count S only where data and reference differ |

A positive score predicts aligned. A negative score predicts misaligned.
Zero records a tie and fails the comparison. The vote abstains on D = +1.
All words with S = −1 and D = +1 are forbidden in the ideal model. The
[decoder](../../../gororoba_quantum/gram_decoder.py) keeps those words and
reports how many occur. A stuck data-reference match erases the vote.
A selector inversion reverses it.

## What disappears under a threshold

The Walsh coefficient W[m] sums the parity of the bits selected by mask m.
Mask 0 gives n, 12 gives sum S and 15 gives sum H. Dividing the second Walsh
transform by 16 recovers every original count. The original score is
2(W[4] + W[8] + W[12]) − n. Agreement removes the two single-wire terms.
A shift between 0000 and 0011 leaves all three decisions unchanged and
changes the spectrum. This supplies a negative control for score-only audits.

The ideal mixture with aligned weight x has normalized coordinates x and
1−x at masks 12 and 15. Thirteen other nonconstant coefficients vanish.
Least squares gives x = (n + W[12] − W[15])/(2n), clipped to [0,1].
Its midpoint decision is exactly the vote. Parseval gives the squared
word-probability distance to the ideal class as the sum of squared count
residuals in Walsh coordinates divided by 16n². The nearest-mixture
calculation doubles the coordinates to avoid halves and divides by 64n².
Both distances include sampling variation. They diagnose departures from
the ideal family without assigning a physical cause.

On eligible December placements the nearest mixture leaves 59.1% of the
squared distance to the aligned endpoint and 50.9% for misaligned. Sum
`nearest_mixture_64n2` across each class and divide by four times the sum
of `distance_16n2`. A single fitted alignment parameter misses substantial
structure. The two largest absolute off-model class-mean coefficients on
aligned patterns are masks 5 and 9, each coupling data to one selector.
Their normalized means are +0.00852 and +0.00814. These rankings use
the same observations that select the masks. The squared distance includes
all scales of mismatch, including shot noise.

## A ratio cancels shared attenuation

Write z = W[12]/(W[12] + W[15]). If expected normalized parities are gx
and g(1−x) for a common positive gain g, their population ratio recovers x.
On the signed endpoints even unequal positive gains preserve that ratio
if the other coordinate stays zero. This identity describes a population
ratio. Finite ratios can be biased. At x = 1/2, gains 1 and 1/2 give 2/3.
A single observed denominator near zero can amplify noise. The replay
leaves estimates unclipped and marks any affected operand unresolved
when the denominator is nonpositive. All eligible pooled denominators in
these records exceed 0.71n. This observed minimum supplies no future gate.

Each operand reuses its [block census](../../../gororoba_quantum/pathion_gram_moment_tower.py).
Sum z with the block multiplicities. The conventional linear estimate sums
4P(00) − 1 with those same weights. The [record](result.json) stores exact
fractions. Count an absolute error of at least 1/2 as a rounding miss.

| Job | Linear misses / 17 | Ratio misses / 17 | Ratio mean absolute error | Single-placement ratio misses |
|---|---:|---:|---:|---:|
| Kingston, November 29 | 12 | 0 | 0.033827 | 15 / 255 |
| Kingston, December 12 | 13 | 0 | 0.054030 | 19 / 255 |
| Fez, November 29 | 13 | 0 | 0.035809 | 17 / 272 |
| Marrakesh, November 29 | 14 | 0 | 0.021864 | 15 / 255 |

For December e₁ + e₆₆ at dimension 128 the linear estimate is 55.1084,
the ratio gives 60.0504 and the ideal nullity is 60. All 61 single omissions
and all eight half-job pools retain correct rounding of all 17 operands.
The largest absolute error across the halves reaches 0.422563. Individual
placements miss 66 of 1,037. Each pool reuses shots and every operand
shares pattern labels. These counts quantify sensitivity, not independent
replications. A fresh test should freeze the estimator and denominator
policy and include interior phase mixtures and zero-nullity controls.

## Exposure and replay

| Shots | Eligible overlapping windows | Original wrong / tied | Agreement wrong / tied | Vote wrong / tied |
|---|---:|---:|---:|---:|
| 128 | 7,871,440 | 101,110 / 41,539 | 164 / 149 | 1,101 / 344 |
| 256 | 7,746,512 | 36,040 / 9,284 | 54 / 12 | 13 / 19 |
| 512 | 7,496,656 | 15,492 / 2,173 | 0 / 0 | 0 / 0 |
| 1,024 | 6,996,944 | 9,411 / 659 | 0 / 0 | 0 / 0 |
| 8,192 | 976 | 0 / 0 | 0 / 0 | 0 / 0 |

Each cell contributes 8,192 − width + 1 windows in stored shot order.
The ranking reverses at short widths. The observations overlap and do
not establish a reduced shot budget. Keep the approved exposure as a
reference. Test agreement at 512 shots on a fresh job alongside the vote
and the original rule, with matched isolated controls for both classes.

Run from the repository root in the [project environment](../../PYTHON.md).

```sh
PYTHON=${PYTHON:-python3}
"$PYTHON" scripts/gram_register.py --self-test
"$PYTHON" scripts/gram_register.py --check docs/evidence/gram-register/result.json
mkdir -p docs/local
"$PYTHON" scripts/gram_register.py --details --out docs/local/gram-details.json
```

Use a fresh output path. The [reader](../../../gororoba_quantum/gram_archive.py)
joins a single packed basis or transfer job to its recorded members and
indexed raw registers. A new compatible run needs a manifest entry with
its directory name under results/live, job ID, shots, prior exclusions
and SHA-256 digests for record.json, collect.json and the acquisition index.
Verify the inputs against independent evidence before pinning. The optional
minimum gain percentage and sensitivity resolution fields guard these
historical observations. Unresolved sensitivity estimates count as misses.
The [basis case](../../../results/live/2026-11-29T063605.864320Z/CASE.md)
excludes replicas whose first-moment mean leaves [0.40, 0.60]. The reader
checks those exclusions directly and requires transfer exclusions to match
the frozen decision. Each register name binds a replica by convention.
The bit order follows the measured circuit and assumes that the stored
register respects that mapping. The historical result pins the read inputs
by digest. Replay checks bytes and joins. Its scope excludes independent
reconstruction of pulse execution or a new hardware admission decision.

The record gives eligible pooled spectra by pattern. `dispersion_n2` divided
by n² gives the population variance of normalized coefficients over equal
placements. For k placements with m shots each, n = km and the numerator
is k times the sum of squared count coefficients minus their squared sum.
The pooled `signed_scores` multiply the raw scores by +1 for aligned or −1
for misaligned, so positive means correct. `first_idle_ones` counts ones on selector 3 in the companion
first-moment circuit. Each job lists both all and eligible window results.
The minimum location gives pattern, zero-based placement and starting
offset. Detail mode adds each placement's spectrum and window tuples in
order of misses, ties, minimum signed score and earliest minimizing offset.
