# Computer-algebra predictions against the retained quantum runs (FC-039)

This audit answers pool row FC-039. For each hardware-backed findings row of [the findings ledger](README.md) that carries a measured value, it compares that value with the exact value a retained computation predicts. The row set is the one of the [hardware reinterpretation audit](hardware-reinterpretation-audit.md). It was read at gororoba-quantum main on 2026-11-30, read-only. The rational exact values cited here were recomputed on the compute workstation with `cd_core` in Fraction arithmetic. The irrational T value (3 + sqrt 5)/8 is the closed form of the retained Ascella scripts, which compute it in floating point (`math.sqrt`, NumPy eigenvectors), and it was not re-derived exactly.

## Controls of the recomputation

- All 1024 `cd_sign` products equal `cd_multiply_exact`.
- An all-plus sign mutation moves the nullity of e1+e18, e1+e10 and e1+e24 from 12, 8 and 12 to 16.
- The 930-operand census gives 342/168/168/252 (A5-177).
- The 465-pair complex table gives (0,16) x171, (4,12) x84, (8,8) x84 and (12,4) x126 (A5-631).
- The default-tiling N_b census gives 384 blocks each at N_b = 1 and 3 (A5-229).
- The cocycle-free ideal (t times the sum of K over the pairs) and the selector contrast N_b/4 match the statevector builders at 10 points.

## Verdict rules

- **Agreement:** within the row's own tolerance, or within its interval or sign where the row is descriptive.
- **Contradiction:** outside tolerance with no tested cause. A `hypothesis:` row does not count as a cause.
- **Explained:** outside tolerance with a tested cause.
- **Recorded:** outside the exact prediction, where the ledger already records the deviation, either as a refuted row or as a surviving row whose finding is the deviation itself. The open part is its cause.
- **Descriptive:** the row states no tolerance.
- **Unresolved:** no exact computation predicts the quantity, or the prediction rests on an unchecked convention.

## Agreement

| Row | Measured | Exact | Note |
|---|---|---|---|
| A5-180 | e1+e18 12.65, e17-e2 11.87, flipped 11.39, cocycle-free -6.78 | 12, 12, 11 (statevector), -6 | the intervals contain the ideal; the cocycle-free interval misses -6 by 0.04 and the row's rule is sign only |
| A5-182 | coset N_hat within 0.15 of 0, 4, 4, 8, 12, 12 on fez and marrakesh; cocycle-free near -2 | nullity 0, 4, 4, 8, 12, 12; block sum -2 | largest deviation 0.1504, which the row itself states as "0.15 at two decimals" |
| A5-192 | coset N_hat within 0.15 of 0, 4, 4, 8, 12, 12 on fez and kingston; cocycle-free near -2 | nullity 0, 4, 4, 8, 12, 12; block sum -2 | largest deviation 0.082 |
| A5-193, A5-198 | null selector contrasts within 2 se of 0; packed minus isolated inside 0.015 | 0 | |
| A5-199 | four-term T: B12 0.727, 0.726; C8 0.649, 0.658 | 3/4 and (3 + sqrt 5)/8 = 0.6545 | inside the 0.07 band |
| A5-228 to A5-230 | forced blocks read 4; fez block profiles | N_b profiles [0,4,4,4], [2,4,2,4], [0,4,0,4], [2,0,2,0] | largest informative departure +0.08 |
| A5-184 | Tuna selector signs, pattern and cocycle-free flip | block sums 2, 2, -4 over 4 | magnitudes 0.35 to 0.72 of ideal, from depth contraction |
| A5-188 | Ascella one-block readings | 3/4, 1/2, 0.6545 | largest deviation 0.023 against 0.07 |
| A5-669 | Garnet s016 15.81, s412 11.99, s124 4.70 | complex nullity 16, 12, 4 | inside the tolerance 2.0; s124 sits 5.2 se above 4 |

## Descriptive: the row states no tolerance

| Row | Measured | Exact | Note |
|---|---|---|---|
| A5-234 | o64 28.12 and 28.25; o128 60.38 and 61.29 | 28 and 60 | raw minus exact up to +1.29 |
| A5-372 | Ascella kernel slice | 1/2, 0, 1, 0, 1, 1/2 | largest deviation 0.0129 per returned event |

## Recorded deviations: the ledger already holds them, the cause is open

1. **ibm_kingston null blocks (A5-194 and A5-197, both refuted).** Readings of -0.03 and +0.0127 where the exact value is 0. Candidate cause: A5-196, a hypothesis. Cheapest check: a readout-calibration arm on the same placements, A5-196's falsifier, which needs a new job. Offline alternative: refit the confusion matrices from the in-job readout circuits.
2. **Tuna-17 null +0.0164 (A5-185, refuted), reproduced across two series.** Candidate cause: A5-186, a hypothesis. It proposes an X90 over-rotation of +0.0295 rad that two independent compiles reproduce in size and sign. At the 6-CZ routing, the preregistered rule of the Tuna-17 series read `unresolved_batch` (b0/base replicate chi2 34.86 > 10.83), so the cause is open on hardware.
3. **Class gap on e2+e27 (A5-231, refuted, t 8.27).** Candidate cause: A5-233, a hypothesis. Cheapest check: run `nhat_bias.py` with per-bit assignment errors fitted from the same placements.
4. **Zero-character leak of 0.010 to 0.016 (A5-240, survives as the finding that the leak exists).** The exact leak of those N_b = 0 blocks is 0. Cheapest check: a Walsh decomposition of the retained output-relabeled blocks.

No measured value contradicts its exact prediction without a ledger row that already records it.

## Explained

The Ascella two-block mirror failure (A5-189), 9 of 46 readings beyond 0.07 where the exact mirror difference is 0, has a tested cause: the served mesh (A5-200, persistence r 0.9966, 0 of 46 beyond 0.07 under a per-mesh table). Its mechanism is open.

## Unresolved

- No exact prediction applies: A5-179, A5-195, A5-196, A5-239, A5-242 and A5-266, which are noise, readout or channel models, and A5-186, A5-187, A5-190, A5-191 and A5-201 to A5-204, which are instrument rows.
- A5-213: the magnitudes need the statevector ideal contrast per sector.
- A5-232: the orbit separation needs `hardware_orbits.classify` rerun over the 252 nullity-12 operands.
- A5-241: the flatness family needs a replica-block bootstrap null.
- A5-669: the s124 residual and the plain mutation need the statevector check of the complex map, then a Garnet noise replay at calibration set a8782702.

## Rows without a measured value

A5-206 to A5-212, A5-219, A5-233 and A5-632 of the FC-038 set carry no measured value to compare: they are orbit, arc, hypothesis or open-prediction rows.

## Reach of the computer-algebra results

The search covered 204 ledger rows whose basis matches a computer-algebra keyword, and 174 results-store records. Of these, only the python-flint nullity rows reach a hardware quantity: A5-177, A5-630, A5-631, the orbit placements of A5-206 and A5-207, and the twin relation A5-606. The Gauss-image ideals, Hilbert functions and E8-bar closure records (RES-0020 to RES-0174 of the infrastructure results store) predict no measured quantity. The hardware readings reach nullity, block level and N_b profile only, so nullity 12 cannot separate V, VB and B9 (A5-206). The scope holds for the keyword filter used.
