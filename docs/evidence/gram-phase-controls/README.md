# Gram phase and placement controls

The [predictions](prediction.md) precede the replay. The [results](result.json)
use the four [historical jobs](../gram-register/runs.json) and their existing
exclusions. Run `python3 scripts/gram_phase_controls.py` from the repository root
and compare standard output to the results. The [reader](../../../gororoba_quantum/gram_archive.py)
verifies the joins. The [analysis](../../../gororoba_quantum/gram_controls.py)
uses zero-based placement and batch indices.

## A prefix misses the original failures

All three rules clear all 976 eligible first batches of 512 words.
The exploratory partition into sixteen disjoint batches per cell gives
30 wrong and four tied original decisions in 15,616 batches. November Kingston
accounts for six failures on sites 5 and 8. Marrakesh accounts for 28 on
sites 2, 12 and 15. Replica 11 there stays excluded. Agreement and vote clear
every batch. Each failure row gives pattern, placement, batch, rule and raw score.
Repeated batches share circuits and calibration. Stored order supplies offsets,
without establishing elapsed time or independent trials. The [fresh case](../../../results/live/2026-12-13T063559.299454Z/CASE.md)
tests prefix transfer separately.

## Which coefficients transfer?

Each mean divides the sum of signed counts by eligible sites times words per
site for that class. Masks 5 and 9 each couple data to a selector. The final
columns give packed minus isolated signed counts on the first misaligned
pattern at placement zero, each with denominator 8,192. The recorded physical
sites match. Routing, readout and drift can still contribute.

| Job | Aligned 5 | Aligned 9 | Misaligned 5 | Misaligned 9 | Δ12 | Δ15 |
|---|---:|---:|---:|---:|---:|---:|
| November Kingston | .005910 | .007979 | .000954 | .000525 | 20 | −32 |
| December Kingston | .008523 | .008136 | .000134 | −.001158 | −220 | −24 |
| Fez | .005449 | .006939 | .001112 | −.000689 | −18 | 120 |
| Marrakesh | .004012 | .004329 | .000169 | .001093 | 102 | −10 |

Aligned signs recur on 53 of 61 sites for mask 5 and 56 for mask 9.
December Kingston supplies the initial selection. The other jobs give 39/46 and 41/46 positive sites. Cross-job sign agreement
remains descriptive. Both isolated differences change sign across jobs.
A causal comparison needs both endpoint controls with matched routing and
exposure, plus independent assignments of packing conditions.

## A continuous alignment differs from nullity

Rotate the antidiagonal branch by exp(iθ) and its adjoint by exp(−iθ).
The selector expansion in the [decoder derivation](../gram-register/README.md)
splits equal and opposite selector signs into cosine and sine terms on
data-reference disagreement. Write x = cos²θ for an originally aligned
block and sin²θ otherwise. The resulting word law is
(1 + x S + (1−x) H)/16. The determinant has squared modulus 4(1−x).
All 272 circuit distributions agree within 1e−12. All 240 interior matrices
have rank two. At π/4 the ideal selector probability is 3/8, x is 1/2
and nullity is zero. Weighted interior alignment therefore measures a
continuous moment. With respective gains a and b the Walsh ratio E[S] / (E[S] + E[H])
is ax/(ax+b(1−x)). Equal positive gains recover x. At the midpoint
a = 1 and b = 1/2 give 2/3. Hardware testing needs independently measured
gains and interior controls.

## Ten-tile crossover sensitivity

The fresh read with `python3 scripts/heron_placement_screen.py` on December 13 UTC
admits 10 Kingston, 8 Fez and 4 Marrakesh placements at half the best score,
from 13, 10 and 9 before that cut. The [twelve-tile design](../../design/heron-offset-crossover.md)
fails this screen. A ten-tile alternative has zero spare Kingston tiles.

Each block uses four circuits on the same ten tiles. Blocks reuse tiles.
Hold the two monitor tiles fixed within each block. Pair the eight real tiles
by equal initial sign and opposite treatment. Flip each pair independently
between D and T over all four columns. Each pair contributes four positive
and four negative cells using coefficients (+1, −1, −1, +1) for D−, D+, T−, T+.
For F = P(D−) − P(D+) − P(T−) + P(T+) on zero-event probabilities, set each positive cell probability to p = 1/2 + F/4
and each negative one to 1−p. Complementing the negative outcomes makes the
score plus 4n binomial with 8n trials at p for n independent shots per cell.
Condition on the number of nonzero scores among 120 pairs across 30 blocks.
Use the largest lower binomial half-probability tail at most 0.025 and its
reflection. Average over the binomial count of nonzero scores.

| Shots per cell | Null rejection | Power at either sign of 0.015 |
|---|---:|---:|
| 128 | .03829 | .51584 |
| 256 | .03821 | .81558 |
| 512 | .03835 | .98254 |

The two-sided sign test clears the model targets at 256 and 512 shots.
This calculation assumes independent identical pairs and symmetric Bernoulli
cells. It discards magnitudes. It gives a different test from the existing
weighted randomization statistic. Tile heterogeneity, interference and
shared frame noise can change power. Schedule and assignment validation
remain prerequisites for a hardware case.

The record gives F in thousandths. Integer binomial masses start at q^(8n)
for q = 2000 − 1000 F and denominator 4000^(8n). The successive-mass
ratio at count k is (8n−k)(4000−q)/((k+1)q). The deterministic endpoint
q = 0 puts all mass above the tie. Round the three sign masses down to
multiples of 10⁻¹⁸. Their exact multinomial sum over rejecting paths is a
lower bound. Adding one minus the retained total mass raised to the number
of switches gives an upper bound. Both endpoints round outward in parts
per billion. The [review record](../../archive/reviews/gram-phase-controls/record.md)
tracks the controls.
