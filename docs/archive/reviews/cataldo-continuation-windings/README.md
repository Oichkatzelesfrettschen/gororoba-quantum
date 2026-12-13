# Sampling the lower side of the continuation rectangle

## Brief at f9b145c64

Read the diff without tools or mutations. Check the two sampled Robin
windings at C = 105/32 against the one-radian threshold. Attack sample
placement, substitution of retained data, validation coverage and the
regression controls. The original validator requires unit bracket and
wide counts, alternating occupied and empty end rectangles, zero odd
counts and unit track counts. Give evidence, severity, remedy and
falsifier for each finding. Identify the cheapest test of a remaining
hypothesis.

## Reconciliation

The acting review and the independent static read by
opencode-go/muse-ember-1.1-free use the same three-file diff.
Commit 400a1c77a addresses the surviving findings.

| Finding | Reader | Disposition |
| --- | --- | --- |
| Samples can miss a complete turn | Both | The count describes the sampled contours. The fine grid bisects every interval but shares every coarse node. |
| A missing rectangle family passes a loop over its entries | Acting | The successor checks family sizes. Its tests remove the last member of each rectangle family. |
| Plausible replacement diagnostics pass validation | Muse | Reproduced with steps 0.1 and minimum 1. The retained reader now checks the digest before assembly. The substitution test rejects this change. |
| Raw and normalized phases might differ | Muse | The denominator in _Shooting.matching in scripts/cataldo_wormhole_stability.py is a sum of two products of magnitudes. A finite positive normalized magnitude excludes zero denominator and zero numerator. Positive real scaling preserves the phase. |
| Mutations miss later entries and disagreement | Muse | The tests now touch the last track and end entries, disagreeing resolutions and missing rectangles. The summary-count mutation checks the successor error directly. |

The uniform-grid continuation reports maxima of 1.561568 and 1.582860
radians. The Python 3.14.7 replay with double-precision complex values
reports 0.524394 and 0.466052 radians. Both counts equal one. A shifted
grid that changes the count would challenge the numerical interpretation.
