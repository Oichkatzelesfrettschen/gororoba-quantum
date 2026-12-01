I'll review PR 1114 read-only against the four claims, starting with the workspace guide, this checkout's guide, and the branch diff.

The checkout guide and the workspace guide are loaded. Next I take the branch diff and the files that carry the four claims.

The reconciliation, the brief, and the G16 script are in hand. I will match each reviewer's verdict to the table and compare the estimator with `nhat_spectral.py`.

The G16 arithmetic holds, and the reconciliation's verdict column matches the five reports. The headline that the bit-4 gap is refocusable by XX decoupling and depends on the device is broader than the six runs. Two antipattern citations do not match the records they name.

The artifact is a review record plus one Walsh-gap script. The field is a statistical reading of retained Heron counts. Checks were a formula comparison with `nhat_spectral.py`, a recomputation on the six `collect.json` files, `power_at` at both scatters in `power.json`, and the per-PUB compile record `results/live/pathion_complex_map_coherent_phase.json`.

## Findings

**1. The XX-and-device hypothesis is not the narrowest statement the six runs support. Measured and computed.**

`README.md:45` says the bit-4 gap is refocusable by XX decoupling and that its size depends on the device. The three Kingston arms of 2026-11-30 use the same eight physical-qubit tuples, in the same order, so placement does not explain the collapse. The compile record separates the arms:

| Arm | CZ per replica | Depth | Duration (µs) | CZ partner order vs baseline | G16 mean (t, p) |
|---|---|---|---|---|---|
| Baseline | 149 | 452 | 16.352–18.312 | — | −0.165 (−3.24, 0.014) |
| `--dd XX` | 157 | 448 | 16.52–18.48 | differs (pubs 9–10) | +0.004 (+0.18, 0.86) |
| `--dd XX --twirl` | 149 | 452 | same as baseline | equal | −0.012 (−1.16, 0.28) |

Pubs 9 and 10 are `ckmap_e1pe26_minus` and `_plus`. Their packed CZ counts are `[1192, 1256, 1192]`. The twirl program has 6240 delay-adjacent X gates against 1628 on the XX program, a ratio of 3.83. The 4.16 figure at `README.md:51` and `CASE-approval.md:77-79` is the maximum over the eleven PUBs, on the three PUBs whose three arms share a partner order. It is not the ratio on this unit.

The schedule-matched collapse is XX plus twirling plus a denser decoupling schedule. The XX-only collapse is a different compile (157 CZ, different partner order, seeds 266 and 268). Paired t stays above 2.5 after dropping the baseline replica whose visibility is −0.0635 (XX t 3.08, p 0.022; twirl t 2.53, p 0.045). That replica does not carry the result.

The no-DD device comparison is four separate compiles:

| Run | CZ | Duration (µs) | Shots | n | G16 | t | p |
|---|---|---|---|---|---|---|---|
| fez, PR 1077 | 149 | 14.472 | 32768 | 7 | −0.126 | −4.53 | 0.004 |
| kingston, PR 1077 | 155 | 16.5–18.4 | 32768 | 10 | −0.125 | −1.59 | 0.147 |
| marrakesh, PR 1077 | 155 | 17.7–18.1 | 32768 | 8 | −0.020 | −1.51 | 0.176 |
| kingston baseline | 149 | 16.35–18.31 | 16384 | 8 | −0.165 | −3.24 | 0.014 |

Fez is 1.03 standard errors away from the retained −0.155 (`README.md:40`). Kingston PR 1077, after dropping the replica with visibility 0.0034, has mean −0.063 and t −1.15. Marrakesh does not reject zero. The two rejects share 149 CZ and differ in duration by about 2 µs. `README.md:40` calls this recurrence at the retained fez size, and calls the size device-dependent. The runs support a gap near −0.13 to −0.16 on two 149-CZ compiles, one on fez and one on kingston.

The narrower statement: on these eight Kingston regions, G16 is −0.165±0.051 with no decoupling and −0.012±0.010 on the arm that keeps that CZ partner order, depth, duration, and qubit map while adding XX and twirling. A separately compiled XX arm reads +0.004±0.021 at 157 CZ.

The check that settles the cause is one frozen ISA with four arms: baseline, XX only, twirl only, and both. `README.md:121-124` already names the zero-QPU form, a noise model with static ZZ against slow dephasing. That run is not in this diff.

**2. The power row cites the scatter that does not produce 0.926 and 0.644. Computed.**

`README.md:91` says those powers sit at scatter 0.083 and 0.082, a pair-difference standard deviation. `power.json:184-185` gives e1+e26 `sd_per_replica` 0.09062 and `sd_pair_difference` 0.08346. `power.json:19-20` gives e1+e18 0.08082 and 0.08180. Recomputing `orientation_bit_analysis.power_at` at n = 11 and alpha 0.05/16:

| Scatter | e1+e26 | e1+e18 |
|---|---|---|
| `sd_per_replica` | 0.926 | 0.644 |
| `sd_pair_difference` | 0.965 | 0.630 |

The headline powers are the per-replica column. `orientation-merged.md:223-224` says the table uses 0.083 and 0.082. That sentence does not match `power_at`. `README.md:79-81` is right that the e1+e18 pair differs by about one percent (0.644 against 0.630). It does not record that e1+e26 moves from 0.926 to 0.965. The measured region scatters 0.147 and 0.125 remain larger than either planned column. No gate prices power. The "carried today" cell of that row holds. The citation does not.

**3. The shared-null row's second number is not in the record it cites. Measured.**

`README.md:100` says the s808 null is 0.016, then −0.048. `results/iqm/runs/2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel/analysis.json` has one s808 estimate: ratio 0.0162, n_c 8.13, dd 0.0134. `ledger.tsv:648` uses "null ratio 0.016" for the s412 plain mutation, and says the three subtracted estimates share that one s808 reading. No `analysis.json` under `results/iqm/runs/` has a second s808, and no document in `docs/` pairs s808 with −0.048. The shared-null fact is in the ledger. The pair of numbers is not. "Carried today: no" matches the absence of a covariance gate. The citation fails.

**4. The verdict table matches the five reports. Record.**

| Claim | agy | glm | grok | codex | deepseek | `README.md:19-22` |
|---|---|---|---|---|---|---|
| 1 unresolved | confirmed | proved | holds | confirmed | confirmed | holds, 5 of 5 |
| 2 two-job rerun | falsified | falsified | fails | falsified | falsified | refuted, 5 of 5 |
| 3 device question | confirmed | proved | holds | confirmed | confirmed | holds, 5 of 5 |
| 4 identifiable at 92–102 CZ | falsified as implemented | split | falsifier misses, rate unidentified | partly falsified | weakened | split |

None of the five affirms claim 4. "Split" names that label difference. The shared content in the evidence cell, visibility 0.32 to 0.47 with the Walsh scatter hiding the effect, is what every report says. Codex's four powers 0.817, 0.535, 0.536, 0.238 are his. agy reports 0.814 and 0.530, and glm "about 0.80 and 0.50", for the two G16 tests only.

**5. The G16 script matches the spectral estimator, and the JSON matches a recomputation. Computed.**

`nhat_spectral.py:3-5` defines lambda_a as the Walsh coefficient of the contrast divided by the coefficient of the ideal sign. `nhat_spectral.py:95-98` defines the gap as lambda_a − lambda_0. `g16_dd_reading.py:40-43` is the same Hadamard matrix as `nhat_spectral.py:48-53`. `g16_dd_reading.py:56-58` is lambda_16 − lambda_0. On the ideal sign of `ckmap_e1pe26`, n = 32, the coefficient of character 0 is 0.25, and the coefficient of character 16 is −0.75. Both sit in the support {0, 4, 10, 14, 16, 20, 26, 30}. The maximum absolute difference between the script's gaps and `nhat_spectral.coefficients` is 0 on all six runs. The maximum absolute difference from `g16_dd_reading.json` is 4.6×10⁻⁷, the six-decimal rounding. Visibility differs from the JSON by at most 5×10⁻⁵, the four-decimal rounding.

agy's paired t is −3.48 (`agy-neon-high.md:7`). The script's paired difference is treatment minus baseline, t +3.477 and +3.073. The means match. The sign is the subtraction order. `README.md:26` says the script reproduces the reading exactly. It reproduces the means.

## Beyond the evidence

The diff asserts a cause, XX decoupling, and a device dependence. The evidence is a collapse on one matched arm that also twirls and densifies decoupling, a collapse on a recompiled XX arm, and two significant no-DD means at 149 CZ. The frozen four-arm ISA, or the noise-model sweep already named at `README.md:121-124`, is the check that separates XX, twirl, and a changed compile. A marrakesh or second-kingston compile at 149 CZ and the baseline duration is the check that separates device from schedule.

## Conjectures

- The matched-arm collapse is idle-window XX, and twirl is idle. Falsifier: on the baseline ISA, an XX-only arm stays near −0.165, or a twirl-only arm reaches 0. Cheapest test: the noise model at `README.md:121-124`, then one frozen ISA if the model says both mechanisms can move G16 by 0.15.
- Fez and the Kingston baseline are one gap of about −0.14 at 149 CZ. Their means differ by 0.039 against a combined standard error of 0.058. Falsifier: another 149-CZ no-DD run whose mean is inside ±0.05. The marrakesh run is not that test. It is 155 CZ and about 17.7 µs.
- The Kingston PR 1077 mean is a low-visibility replica sitting on a small gap. Dropping |visibility| < 0.05 already moves it from −0.125 to −0.063 and leaves it compatible with zero. Falsifier: the same ten regions, read again at visibility above 0.2, returning a mean near −0.15.

The estimator, the JSON, the shared Kingston placement, and the verdict column are sound. The sentence to narrow before anyone spends QPU time is `README.md:45`.
