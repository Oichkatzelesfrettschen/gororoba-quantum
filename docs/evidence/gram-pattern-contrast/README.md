# Gram decoder discrimination and matched measurements

The [predictions](prediction.md) precede this replay of five visible IBM jobs.
The [original manifest](../gram-register/runs.json) and [additional
acquisition](additions.json) pin the inputs. The [reader](../../../gororoba_quantum/gram_archive.py)
checks raw shots, layouts, histograms and exclusions. The [replay](../../../scripts/gram_contrast_replay.py)
keeps 78 job-site combinations and 16 second moments per site. Each has
8,192 words. A site denotes a placement within a job. Some layouts recur.

## Decoder discrimination

Each row splits every register into disjoint batches in stored order.
Failures include ties. Different widths reuse the same data.

| Shots | Decisions | Original | Agreement | Vote | Agreement alone fails vs vote | Vote alone fails vs agreement |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 638976 | 159198 | 20775 | 4842 | 18462 | 2529 |
| 32 | 319488 | 43097 | 1515 | 459 | 1475 | 419 |
| 64 | 159744 | 8621 | 72 | 76 | 72 | 76 |
| 128 | 79872 | 1248 | 3 | 14 | 3 | 14 |
| 256 | 39936 | 172 | 0 | 0 | 0 | 0 |
| 512 | 19968 | 34 | 0 | 0 | 0 | 0 |

The [integer record](result.json) codes failures with weights 1, 2 and
4 in rule order. For example, sum bins 2 and 3 for agreement failures
with a correct vote. The first-batch table uses the same encoding.
Both parity rules improve strictly over the original in each job at
16 through 256 shots. At 512 all 1,248 first batches pass every rule.

At 128 shots the 14 vote failures come from Marrakesh placements 10
and 12, with five and nine failures respectively. Placement 11 stays
excluded by the earlier health rule. At 64 shots removing Marrakesh
leaves 24 agreement failures and zero vote failures. The pooled crossover
depends on the job mix. Widths nest, sites share shots and calibrations,
and these counts carry no independent-trials confidence bound.

## Resolving the two masks

For each word let A and B be the parity signs at masks 5 and 9. Their
product is selector parity at mask 12. The common count C sums (A+B)/2
on all words, so only equal selectors contribute. The differential count
D sums (A−B)/2 and sees only opposite selectors. The inverse gives
W5 = C+D and W9 = C−D. Absolute common dominance is equivalent to
positive W5 times W9. It tests agreement of signs, including the case
where both are negative.

| Job in manifest order | Matching site signs | Sum C | Sum D | Packed minus isolated C | Packed minus isolated D |
|---|---:|---:|---:|---:|---:|
| Kingston, November | 119/120 | 6827 | −1017 | 0 | −84 |
| Kingston, December transfer | 117/120 | 8188 | 190 | 62 | 68 |
| Fez | 124/128 | 6495 | −781 | −13 | 37 |
| Marrakesh | 111/120 | 4100 | −156 | −197 | −39 |
| Kingston, December prefix | 132/136 | 6842 | −564 | 76 | −56 |

The middle columns pool eight aligned patterns over eligible placements.
Every aligned pattern has |C| > |D| on each job. Five patterns have
positive C and three have negative C. All eight pooled signs match the
first job on each later job. The first row contributes to the reference.
The four other jobs match on 484 of 504 site-pattern observations.
This exploratory comparison identifies a recurring pattern signature.
Its cause remains open. The same compilation choices could recur too.

The last two columns use only one misaligned pattern on placement zero,
8,192 words in each arm. Both contrasts change sign. They cannot estimate
an aligned packing response. Sarovar and colleagues distinguish context
dependence from marginal association in [Detecting crosstalk errors in
quantum information processors](https://doi.org/10.22331/q-2020-09-11-321).
The public library holds their [versioned source](https://arxiv.org/src/1908.09855v3)
under SHA-256 `fcb0d3536a146159f652a15f7b1170a8960aacaaeb69d3819f7a3dfc4dd6d075`.

## Next measurements and decision rules

The [logical circuit builder](../../../gororoba_quantum/gram_contrast.py)
uses four consecutive wires per replica. Its two modes separate a short
job from the longer control study. Neither mode submits. A live case still
needs fresh placement, a calibrated timing and noise plan, review, new
seeds, approval and a guarded collector for the new arm names.

1. **Standalone transfer.** With an empty probe tuple, run just the 34
   packed circuits at 512 shots each, including both assignment controls
   and all first moments. Target at least eight disjoint replicas.
   Require every wire contrast at least 0.8 and every site's average
   first moment in [0.4,0.6]. Missing data or failed health void the test.
   Score every eligible second moment once. A single parity error or tie
   refutes joint transfer. Report original outcomes separately. The case
   tests transfer. A distinct 32-shot comparison has more retrospective
   discrimination between the two parity rules.
2. **Isolation.** With two probe sites the builder adds 32 single-site
   circuits, one per pattern and site. At 8,192 shots compare packed
   and isolated C and D per pattern at each site, divided by exposure.
   Average paired differences separately by class. Retain both signs
   before pooling. Require identical physical mapping, local instruction
   sequence, measurement assignment and calibration in each pair.
   Reject unmatched pairs. Logical wire identity alone cannot guarantee
   those conditions. Repeat with randomized context assignment under a
   separately qualified schedule before attributing a causal effect.
3. **Phase response.** Three more packed circuits complete a 69-circuit
   panel. The first misaligned block at phase zero supplies the low
   endpoint. The opposite endpoint has phase π/2. At ±π/4 the ideal
   mixture weight sin²(θ) equals 1/2. For either parity coordinate y
   (W12 or W15), the odd residual is y(+)−y(−) and the even residual
   is y(+)+y(−)−y(0)−y(π/2). Under an affine response both expectations
   vanish. A phase shift δ changes the odd mixture contrast by sin(2δ).
   A term b x(1−x) in the response changes the even residual by b/2.
   Other mechanisms can give the same residuals. These are diagnostics,
   with sampling uncertainty and rejection thresholds still to qualify.

For equal exposures let L and H denote measured two-coordinate endpoints,
d = H−L and u = y−L. The line estimate is (u·d)/(d·d). The signed area
d₁u₂−d₂u₁ measures deviation perpendicular to that line. The estimate
cancels distinct constant channel gains and offsets under the affine model
at population level. For L = (0,40), H = (80,0) and y = (40,20), the old
ratio gives 2/3 and the projection gives 1/2. This synthetic example tests
unequal gains. The code rejects reversed or flat coordinates and preserves
out-of-range estimates. Small spans amplify endpoint noise. An interior
weight measures alignment, and the [phase sweep](../gram-phase-controls/README.md)
gives full rank at every tested interior point.

## Reproduction

Run from the root with the pinned CI interpreter.

```sh
PYTHON=${PYTHON:-python3}
"$PYTHON" -B -W error scripts/gram_contrast_replay.py | cmp - docs/evidence/gram-pattern-contrast/result.json
"$PYTHON" -W error -m pytest -q tests/gororoba_quantum/test_gram_contrast.py
```
