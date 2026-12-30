# A signed TESS contrast on Kingston, offline case

## Predictions before computation

Use the same Pi Mensae 100-cadence fixture as PR 1634. The input and its quality cuts are retrospective.
This device experiment is prospective. Fit only an unknown constant with inverse SAP variance weights.
Split the accepted sequence into three equal bins, retain the two contrasts perpendicular to that constant,
and compare the residual to a center brightening, first-bin time shift, an exactly orthogonal null
and a unit center injection on a flat baseline. Reverse every template to represent a dip.

The two independent real state loads should give the classical signed cosine within 1e-9 on X and zero on Y.
The planted arm should give +1 and its reversal -1, the null zero. Squaring loses the reversal.
An imposed +0.2 rad phase on the selector should rotate the sign-odd contrast from X toward Y.
Symmetric template reversal should remove fixed additive readout bias but leave attenuation.

Hardware hypothesis, still untested. Selector 151 on edge 151-138 is more sensitive to a wait than
the reversed assignment. Compare 310 dt after the last CZ to no wait, using both quadratures.
The earlier seven-CZ result motivates this test but does not predict the size or sign for two CZs.
Primary statistic on the planted pair is the difference between mappings of the waited minus prompt
sign-odd Y. Require magnitude above four worst-case independent-shot standard errors and consistent
direction across passes. Otherwise report unresolved. Require sign-odd X above 0.8 on both prompt
planted arms and absolute prompt null below 0.15, else reject interpretation. No other primary comparison.

One prospective job, four pairs, two signs, two mappings, two waits, two quadratures, forward then
reverse order, 256 shots per circuit. Reject above 128 circuits, 32768 shots, two CZ per circuit,
20 modeled standard seconds or 0.34 RU, or without fresh authorization. No external calls.

## Offline result and replay

The [manifest](kingston.json) binds the source, three sufficient-statistic pairs, four vector
pairs and all 128 ordered rows. Run from the repository root with the requirements installed.
The first command uses the retained sums. The second also verifies the original
[40,320-byte Lightkurve fixture](https://raw.githubusercontent.com/lightkurve/lightkurve/f762d52b09f0e928b691e4a5700dcb849fcbcb27/tests/data/test-lc-tess-pimen-100-cadences.fits).
Set PIMEN to its local path. Both commands are offline and never construct a provider client.

```sh
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
python3 scripts/kingston_signed_box.py --check
python3 scripts/kingston_signed_box.py --fits "$PIMEN" --check
python3 -m pytest -q tests/scripts/test_kingston_signed_box.py
```

The original prediction was committed locally before the calculation, then replayed unchanged
on updated main. Simulation uses deterministic two-wire state vectors, no sampled counts or seeds.
The [tests](../../../tests/scripts/test_kingston_signed_box.py) include direct weighted regression,
a constant shift, a corrupt file, synthetic integer counts and refusals of both provider modes.

### What the two amplitudes mean

Each bin stores sum w and sum wy for 33 accepted cadences. Here w is inverse squared SAP error,
quality is zero and flux and positive error must be finite. Divide to recover means, multiply by
sqrt(sum w), then project out the similarly weighted constant. The two orthonormal rows in
[contrasts](../../../scripts/kingston_signed_box.py) span this plane. For a template constant
within each bin, the discarded within-bin residual is orthogonal to the template. No inner
product is lost under this diagonal noise model. For arbitrary whitened vectors the missing
term is bounded by the product of their omitted norms. A narrow caustic may be lost entirely.

With residual z and fixed unit template h the independent Gaussian log likelihood difference
is z dot h minus 1/2. More generally multiply the signed cosine by both norms and subtract
half the squared template norm. Reject zero information before normalization. These are
illustrative scores with estimated photometric errors and no red-noise calibration.

| Input | Signed X | Squared | Log ratio for brightening | Log ratio for dip |
| --- | ---: | ---: | ---: | ---: |
| Middle bin | 0.39836 | 0.15869 | 0.91798 | -1.91798 |
| First bin | -0.99350 | 0.98704 | -4.03646 | 3.03646 |
| Orthogonal | 0 | 0 | -0.5 | -0.5 |
| Planted | 1 | 1 | 0.5 | -1.5 |

The shifted response is stronger. The data-dependent null checks implementation only. The
classical calculation already has the answer in two multiplies and an addition after binning.
No sensitivity, denoising, search speedup or astrophysical identification follows. Unlike
[PR 1638](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1638), this asks
whether the device preserves a relative sign through a controlled load.

### Hardware question

Angles a and b are twice atan2 of the two coordinates of z and h separately. Prepare a selector
in plus, rotate the data by (a+b)/2, apply CZ, rotate by (a-b)/2 and apply CZ. Conjugation by Z
reverses the latter rotation only for selector one. This prepares the two real rays with their
relative sign intact. Measure selector X or Y using a final basis change. The compiler uses six SX,
eight RZ (nine on Y), two CZ and one readout, plus two parallel 310 dt delays on waited arms.
Depth including measurement is 14 to 16. Each compact circuit is laid onto 156 wires, reversing
selector and data between 151 and 138. The [historical Target](../calibration/history/ibm_kingston/20261229T1814020800.json)
checks operations and physical operands. The row hash covers ordered native operations with angles
rounded to 12 decimal places. Timing alignment, runtime scheduling and the current Target remain unverified.

The asymmetric readout channel uses e10 for a false one and e01 for a false zero, giving
offset e01 minus e10 and gain one minus their sum. Predicted planted X after sign differencing
is 0.98877 on 151 and 0.94922 on 138. Prompt Y after differencing is zero. A planted 0.2 rad
selector rotation gives Y about 0.19644 and 0.18858. A common rotation mostly cancels between
mappings. No relaxation, CZ error or drift is fitted. Only a hardware run could measure present
mapping-dependent phase transfer. Reversing the mapping changes both wires and cannot localize a cause.

The [prior experiment](../kingston-cz-growth/rested.json) on 151-138 with neighbor zero saw
0.577 ± 0.028 rad with a 310 dt wait behind each of seven CZ gates and 0.082 ± 0.023 behind
the last alone. Its [receipt](../../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/job_metrics.json)
records 22 legacy seconds and 0.350709 RU. The saturation question in
[PR 1645](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1645) remains separate.

For each row decode 2 times zero count divided by 256 minus one. Half the plus-minus difference
cancels additive bias. The four such terms per pass have total variance at most 2/256 under
independence. Averaging two passes gives standard error at most 1/16. The decision threshold
is 0.25. The smaller prior angle would be unresolved even if fully transferred to one mapping.
This is a large-fault screen. Do not spend for a precision replication. The synthetic reducer
takes 128 zero counts in manifest order and returns two effects and invalid, unresolved or contrast.
A live adapter must bind PUB identities and shot totals before reduction. Submission order alone
cannot certify drift cancellation. Do not interpret a contrast as a significance claim under correlated shots.

### Budget and stop conditions

The [planning convention](../../../gororoba_quantum/QPU_OPTIMIZATION.md) supplies a 2.3 s
overhead scenario and the [platform record](../../notes/ibm_heron_platform.md) a 250 microsecond
repetition delay. Charging both reset proxies and all instruction durations serially gives
6956 to 9436 ns per shot before repetition delay. Total 10.76057 s or 0.17934 RU under
[standard QPU pricing](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview).
With five seconds overhead the estimate is 13.46057 s. These scenarios cannot bound actual billing.
The offline guard rejects excessive modeled work. Live ceiling here is zero. Open Plan lacks
[server dry run](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/dry-run-jobs).
A future separately reviewed adapter needs fresh Target, layout, calibration, timing and quota checks,
enforceable caps, owner approval and the repository's [binding comparison](../../notes/ibm_quantum/qpu-submission.md).
No adapter or provider mode is enabled here.

### Survey boundary

The signed box approximates a brightening or eclipse only. [Self-lensing cancellation](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1636)
can suppress either signal. [Gaia23bra b](https://arxiv.org/abs/2607.01853) is a published
microlensing control. No matched TESS series for that event was validated here. A next test needs
time-aligned TESS S63/64 samples and [Gaia epochs](https://gsaweb.ast.cam.ac.uk/alerts/alert/Gaia23bra/)
with separate bandpass and blend fits. Fit a single lens outside the crossings, test a frozen binary
residual on held-out crossings, reverse and shift it, and report the omitted norm bound.
[Euclid Q2](https://arxiv.org/abs/2606.25883) offers separate crowded-field PSF controls outside
this sightline. [DR1 galaxy lenses](https://pubs.euclid-ec.org/public/dr1/lines.pdf) do not supply
matched stellar epochs. No Gaia or Euclid measurement enters these state loads.

## Separate focused prediction, before the new computation

Preserve the 128-row case and its 20-second model limit unchanged. This alternative replaces it
entirely for planning. Its primary observable D is the same raw difference of sign-odd Y changes
on the planted pair. Predict a larger positive wait response for selector 151. A negative result
above threshold falsifies the direction. Use a two-sided screen and report both assignments.

Use 16 primary rows. Reserve 256 shots each on 56 controls covering signed planted X and null Y
at both waits, and signed prompt X for center, null and shift, on both mappings in both passes.
Alternate edge order on successive blocks and reverse all rows on pass two. Compare primary
allocations 256, 4096, 5120 and 6144 per row. Choose the largest passing 30 seconds including
the five-second overhead stress and 0.5 standard RU, with at most 100000 total shots in one job.
This budget allows about one additional order of magnitude of primary precision in variance
without paying for a second job. Actual quota and price are unknown. Live ceiling remains zero.

Under independent shots require |D| > 4/sqrt(N) and equal nonzero pass signs. Report the common
response and the difference of phase changes from atan2(Y,X). Require agreement of sign and
absolute phase difference above 0.04 rad as a veto against gain leakage. In each pass and mapping
require both planted X > 0.8, absolute null < 0.18 in each measured quadrature, center X > 0.15,
shift X < -0.75. Reject pass differences in D above 6/sqrt(N). Otherwise return unresolved
when the effect fails the screen. This is conditional on shot independence and valid pairing.

Predict over 85 percent marginal Gaussian screen power at a transferred +0.082 rad only on 151
under the retained readout channel, and failure of that power target under within-row exchangeable
correlation 0.001. Show common phase, half transfer, reverse and zero effects. Report uncertainty
under independent rows with correlation 0, 0.0001 and 0.001. Require independent evidence of
adequate power including drift before spending. A prospective resolution of the earlier physical
effect requires its own experiment because neither the load nor the comparison is the same.

## Focused result and reproducible handoff

The [focused manifest](kingston-focus.json) references the original rows by zero-based index.
Its [offline checker](../../../scripts/kingston_focus_box.py) regenerates the original ISA hashes
from the retained calibration, checks both manifests, and recomputes the allocation and power table.

```sh
python3 scripts/kingston_focus_box.py --check
python3 -m pytest -q tests/scripts/test_kingston_focus_box.py tests/scripts/test_kingston_signed_box.py
```

| Primary shots per row | All shots | Nominal seconds | Stress seconds | Independent SE bound |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 18432 | 7.05145 | 9.75145 | 0.06250 |
| 4096 | 79872 | 22.91501 | 25.61501 | 0.01563 |
| 5120 | 96256 | 27.14530 | 29.84530 | 0.01398 |
| 6144 | 112640 | 31.37558 | 34.07558 | 0.01276 |

Choose **5120** on this grid only. For the same near-zero Y means the primary weights have
equal magnitude and shot costs nearly coincide, so equal allocation minimizes the equal-cost
worst-case variance by convexity. The design reserves 14336 shots for control vetoes. Moving
from 4096 to 5120 costs 4.23028 more modeled seconds for a marginal Gaussian power improvement
from 88.16 to 96.37 percent at the one-sided physical injection below. This assumes one job,
no extra initialization beyond the reset proxies and no additional server transformations.
The nominal and stress standard-QPU scenarios are 0.452422 and 0.497422 RU. Stress leaves
only 0.15470 s of headroom. Neither scenario certifies available balance or a billing cap.

For each pass and mapping take X and Y as half the difference of plus and minus expectations.
Define delta as waited Y minus prompt Y, D as the pass average of delta151 minus delta138,
and common as the within-pass mean of the two deltas. Compute the phase veto by replacing Y
with atan2(Y,X) in D. This suppresses pure gain changes in the simple readout model. The signs
of the two pass effects must agree, with absolute difference at most 0.083853. The absolute
primary cutoff is 0.055902, rounded here only. Opposite means a negative effect passes the same
screen. Invalid means failed controls or drift. Unresolved includes insufficient phase evidence.

### Conditional power and why the case stays offline

For each primary row, the variance of the mean of ±1 outcomes is bounded by
(1 + (N−1)rho)/N for exchangeable within-row correlation rho. Sixteen independent rows with
weights of magnitude 1/4 give the same bound on D. The table uses the normal tails outside
four such standard errors. These are approximations for the primary threshold alone.
Pass agreement, drift, X, null, shift and phase checks can only reduce acceptance.
A four-SE rule by itself is not a distribution-free false-positive guarantee.

| Within-row rho | SE | Fixed-cutoff null tail | Power with adjusted cutoff at +0.082 on 151 |
| ---: | ---: | ---: | ---: |
| 0 | 0.01398 | 0.000063 | 0.9637 |
| 0.0001 | 0.01718 | 0.001142 | 0.7621 |
| 0.001 | 0.03457 | 0.105870 | 0.0487 |

With retained gains the signed signals are 0.08099 for 151 alone, −0.07775 for 138 alone
and 0.00324 for equal rotations. Equal rotations yield common about 0.07937 and zero phase
difference. Half transfer on 151 gives only 13.57 percent marginal power even at independence.
The fixed cutoff must never be interpreted as adjusted for unknown correlations. Achieving
85 percent marginal power at full transfer requires rho roughly below 0.0000633 by the same
normal approximation, from 0.08099/SE ≥ 4 + inverse_normal(0.85). Cross-row covariance can
invalidate even that calculation. Two passes cannot estimate a general drift covariance.

A retrospective diagnostic uses the [original record](../../../results/live/2026-12-30T021736.623400Z/record.json),
replica zero, bit zero of the 151-centered star. These are all eight X and Y rows at seven CZs
with both neighbor states and either no gap or a final 310 dt wait. The variance of 32 consecutive
128-shot block counts divided by the finite-population permutation expectation ranges from
0.728 to 1.471. Absolute half-to-half changes in raw expectation reach 0.03125. These summaries
describe stored order. They do not establish chronological execution, estimate a shared random
offset across a whole PUB or bound rho for this design. Reproduce from a full checkout:

```python
import json, statistics
from pathlib import Path
root = Path("results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/")
for i in (6, 11, 33, 57, 78, 91, 98, 113):
    pub = json.loads((root / f"pub_{i:02}.json").read_bytes())
    bits = [int(b[-1]) for b in pub["registers"]["g0_r0_c"]["bitstrings"]]
    if len(bits) != 4096 or pub["pub_index"] != i:
        raise ValueError(i)
    counts = [sum(bits[j:j+128]) for j in range(0,4096,128)]
    print(i, round(statistics.variance(counts)/(128*statistics.variance(bits)),3),
          round(2*(sum(bits[:2048])-sum(bits[2048:]))/2048,4))
```

**Decision: defer hardware.** The transfer assumption and the required covariance bound are
unverified. The original 0.082 ± 0.023 rad is a seven-CZ last-wait estimate with neighbor zero,
not a differential two-CZ prediction. The primary planted vectors coincide up to sign, so their
response tests the loading circuit and phase reference. The Pi Mensae controls check signs and
coarse discrimination only. No inference here concerns a particular lens, planet or survey yield.

### Adapter contract for a future owner review

1. Input is the exact design SHA-256 e84df5c8937e2e8e41c7fda4cb80fe28405980ddbbb9d6cadd00c5a06e1dd7ce
   and its bound archive. Rebuild each indexed circuit, using selector first and the opposite wire
   second, one classical bit and its listed per-PUB shots. Preserve the two CZs, all delays, signed
   rotations and pass IDs. Do not optimize away repeated loads. Reject split jobs, changed order,
   implicit equal shots, unverified initialization or added twirling or decoupling.
2. A future live adapter must bind a fresh backend identity, Target digest, sampling options,
   actual compiled bytes, independent run nonce, expiry, quota, independent power evidence and
   operator approval through the existing comparison path. Refuse stale, missing or different
   inputs. Historical calibration never drives submission. Reject if a hard cost cap cannot be
   enforced. No provider command exists here. No Open Plan server dry run is assumed.
3. Preserve raw bitstrings and receipt metadata per PUB. Check original provider job identity,
   exact labels, execution blocks, timestamps and count totals before deriving a zero count.
   The synthetic-only interface takes an independent expected nonce and a dictionary with
   offline_token, design and counts. Each counts entry is [token, shots, zeros]. The token is
   binding([nonce, design, ordinal, archive_index, shots, isa_sha256]) using the script's encoder.
   Ordinals start at zero. These checks detect fixture swaps and stale nonces, not intentional
   forgery or provider provenance. [Tests](../../../tests/scripts/test_kingston_focus_box.py)
   exercise sign, gain, null, drift and receipt failures. No receipt authorizes spending.

## Blocked alternative, preregistration before calculation

The original schedules stay frozen. This is a design audit of the synthetic planted Y pair.
Compare 80, 40 and 20 complete blocks at 128, 256 and 512 shots per primary cell.
Keep eight Y cells per block (mapping by wait by sign). In every block add the eight planted X
cells and four signed rows each of null Y, center X and shifted X. Alternate the null wait
across blocks. Compare one control shot per 16 primary shots per cell against twice that rate.
Keep the 30 s stress, 0.5 standard RU and 100000 shot screens. Compare fixed overhead with a
1 ms per-PUB sensitivity and an all-variable attribution of the observed chunk residual.
Do not infer an overhead slope from one job.

For a future trial independently permute four mapping-sign pairs per block. Randomize the
orientation of both waits together by a separate fair bit per block. Keep the matched X
controls in the same orientation, with the remaining controls outside the primary pairs.
Enumerate all orders exactly offline. No draws, actual assignment or hardware authorization.
Test a sharp no-wait null by a two-sided exact sign count on the block differences at 0.001,
discarding ties. This is a different null from equal mapping responses. Separately use a
two-sided paired block t screen at 0.001 for zero mean differential response under independent
normal blocks. Keep the phase veto and signed template controls on pooled data. Power tables
are marginal before vetoes. No selection of the most favorable test after acquisition.

Predict a smaller independent-block row inflation at 128 than 512 for rho 0.001 and diminished
power under cross-block correlation. Test common phase drift, unequal gains, shared and opposite
mapping noise, carryover, and sorting that defeats assignment. Predict a false differential under
one sorted null even when pooled phases agree with the apparent effect. Require verified timing,
no meaningful carryover, independent complete blocks, adequate calibration, both budget limits
and at least 85 percent modeled differential power at full transfer before considering acquisition.
Unknown order or dependence closes admission. The timing metadata inspection precedes this plan.

## Blocked result: timing prevents admission

[Offline audit](../../../scripts/kingston_box_blocks.py) and [frozen results](kingston-blocks.json).
The fixture is the same synthetic planted pair. Actual TESS-derived vectors enter only the controls.
None of these cases measures a sky signal on hardware.

```sh
python3 scripts/kingston_box_blocks.py --check
python3 -m pytest -q tests/scripts/test_kingston_box_blocks.py tests/scripts/test_kingston_focus_box.py tests/scripts/test_kingston_signed_box.py
```

### Assignment and inference

Each block has 28 items. Choose one of the 24 orders of the four (mapping, sign) pairs,
then flip one independent bit to orient all adjacent prompt/wait pairs. Repeat that order
and orientation for X after Y. Finish with the null, center and shift quartets in the same
pair order. Alternate the null's wait by block. For a future approved plan take a distinct
ledger-bound independent uniform QRNG word per block, rejecting words at or above the largest
multiple of 48 in the source range, and reduce modulo 48. Freeze the draw, accepted and rejected
indices, row identities and assignments before exposure. The checker enumerates all 48 codes
for each parity. No randomization has been drawn and no schedule is authorized.

For the sharp null of no wait effect on any slot, conditional on pair order, swapping the
wait bit reverses the entire block difference D. This requires fixed slot outcomes independent
of assignment, including subsequent exposure times, and no interference. A longer wait can
itself move subsequent slots. Require externally verified fixed slot boundaries or evidence
for the timing assumption. Independent fair orientations then give a binomial sign count
on nonzero differences, even with fixed temporal drift. The two-sided exact p is twice the
smaller inclusive tail capped at one. A common wait effect violates this sharp null even
if it cancels in the mapping contrast. This test cannot certify a differential phase.

Separately test mean D using its block sample standard deviation divided by sqrt(B), with
B−1 degrees of freedom. The t model requires independent normal block contrasts. Report both
tests separately and never promote either in place of the other. Pool like cells before
the signed X, null, shift and phase checks above, keeping the two null waits separate.
Pass agreement from the two-pass case does not apply. Unknown covariance or time order
forces an unresolved verdict. These are prospective criteria, with no live data reader.

Let m be the shots in each primary row, rho exchangeable correlation within that row,
k the correlation between the two mapping changes, and c the equicorrelation between
block differences. For equal row variances near Y zero, otherwise independent cells and
equal mapping variances, the model gives

    variance of D per block = 2 (1 + (m−1) rho) (1−k) / m
    variance of mean D = variance of D per block × (1 + (B−1)c) / B

For Gaussian blocks with known c, the naive t ratio inflates by sqrt((1+(B−1)c)/(1−c)).
The corrected statistic has noncentrality equal to signal divided by the modeled SE.
The checker integrates both normal tails over chi-square sample variance with 96-point
generalized Laguerre quadrature. [Tests](../../../tests/scripts/test_kingston_box_blocks.py)
cross-check direct adaptive integration. Sign power uses a binomial tail with success
probability Phi(signal / block SD) only at c zero under continuous normal sampling.
Real discrete ties, control failures and variance estimation can change these projections.

| B | m | PUBs | Marginal t power | Marginal sign power | t power at c = 0.02 | Naive null at c = 0.02 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 80 | 128 | 2240 | 97.61% | 76.49% | 49.67% | 3.83% |
| 40 | 256 | 1120 | 93.55% | 69.49% | 62.48% | 1.19% |
| 20 | 512 | 560 | 77.31% | 42.51% | 56.24% | 0.40% |

Here rho = 0.001, k = 0, and c = 0 unless marked. The 0.08099 signal assumes full
transfer to 151 alone. At B = 40, changing k from +0.5 to −0.5 drops independent-block
t power from 99.98% to 73.87%. At c = 0.1 and k = 0 the nominal 0.1% test rejects
13.54% of nulls if left uncorrected. A shared component cannot be estimated by treating
the same job's blocks as independent. The focused case used a different four-SE threshold.

### Two false contrasts

The deterministic fault calculation reads X and Y at their separate positions among the
first 16 items, with retained readout gains. Equal +0.082 rad waits leak 0.00324 into D,
but the phase difference vanishes. A shared linear ramp from −0.1 to +0.1 rad in intended
order gives maximum absolute D 0.00057 or less. Sorting within each basis so that 151 waited
and 138 prompt run last turns the same ramp into mean D +0.10319 and phase difference
+0.10606 rad. With the intended order but a 0.12 rad turn on 151 only when the previous
item had a wait, mean D is −0.10357 and phase difference −0.10505 rad. Neither model has
a direct current-wait effect. All 48 assignments survive the phase veto in both faults.
These are noiseless counterexamples, not estimates of Kingston drift. Sign reversal and
a complete block cannot fix a broken assignment or a history-dependent response.

### Timing, cost and minimum evidence

The retained [executor metadata](../../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/result_metadata.json)
puts all 138 items into one 21.191491 s chunk, using 4096 shots each and a 20 microsecond
repetition delay. The [job metrics](../../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/job_metrics.json)
give 18.666063616 s of circuit execution. The difference 2.525427384 s includes unknown
fixed and variable work. The archive identifies membership only. Intra-circuit gate timing
cannot date the PUBs. See [pub_windows](../../../gororoba_quantum/live_run.py) and the
[IBM execution order warning](https://quantum.cloud.ibm.com/docs/en/guides/repetition-rate-execution).

The lean controls consume 12800 shots in total, 8, 16 or 32 per control row respectively.
All three designs use 81920 primary and 94720 total shots. The doubled controls raise total
shots to 107520 and stress to 32.749 s, failing both ceilings. For the lean designs the
previous 250 microsecond repetition scenario gives 26.74998 s nominal and 29.44998 s stress
(0.44583 and 0.49083 standard RU). Stress allows only 0.246, 0.491 or 0.982 ms extra per PUB.
Adding an illustrative 1 ms per PUB gives 31.690, 30.570 or 30.010 s. Attributing the entire
prior residual to PUB count instead of a fixed overhead gives 18.30 ms per PUB and scenarios
65.44, 44.95 or 34.70 s. This is a sensitivity envelope, neither a fitted cost nor a cap.
The different repetition delay, server batching and initialization prevent direct transfer.
Any guard times, calibration probes or additional jobs need a new allocation.

**Do not submit.** First seek existing authenticated execution intervals with item and shot
identity. The necessary check rejects missing, repeated, reordered, overlapping and insufficiently
separated windows. A single shared chunk fails. If no such records exist, a separately approved
non-science timing calibration would need distinguishable marker circuits at known boundaries,
actual shot timestamps or equivalent item-resolved spans, and randomized predecessor/washout
pairs with matched durations. Compare repeated independent jobs at two PUB counts holding
shots and duration fixed to estimate overhead and bound drift. Block separation must exceed
a validated memory horizon. Verify the same conditions on the eventual job. Without that
evidence neither the order nor the dependence needed for interpretation is established.

## Separate within-shot case, prediction before the joint calculation

Retire the drift question. On the same four sites as the seven-CZ archive, independently load
the center and shifted Pi Mensae templates (positive and negative cosine), the orthogonal null
and the aligned reference. Their classical signs are known from the first case. Use four cyclic
placements to put every role on every edge. Read four selector bits together in one register.
No subtraction across time. This case asks whether the joint signed outputs show large departures
from factorization while the individual signs remain intelligible.

Primary endpoint in each placement is empirical covariance of the positive and negative
selector signs. Flag absolute covariance above 0.05. Also require center mean above 0.15,
shift below −0.75, absolute null below 0.20 and reference above 0.75 in each placement.
These are descriptive thresholds. Report all 16 cell counts per placement and the half-difference
variance relative to separate independent reads. Keep failed rows. No population claim.

Predict exact agreement with product state probabilities within 1e-9, sign recovery under the
retained independent assignment channels, and no inherent variance reduction. Shared or
anticorrelated flips can change covariance without changing marginals relative to independent
flips of the same frequency. Test a selector swap and a channel erasing all information.
Compare the earlier eight X/Y PUBs on the four stars using same-index bitstrings within each PUB.
These older circuits supply only an alignment and magnitude check, not calibration of this load.

Use the smallest of 256, 512, 1024 shots per placement giving a simultaneous 99 percent
independent-shot Hoeffding half-width below 0.13 across 16 means. Require at most four PUBs,
4096 shots, eight CZs per circuit, seven modeled seconds and 0.12 standard RU under stress.
Reject a hardware recommendation if no additional identifiable endpoint survives or if readout
identity and simultaneous timing cannot be checked. Live ceiling zero.

## Joint result: a distinct observable, weak sensitivity

The [checker](../../../scripts/kingston_joint_box.py) replays a separate, order-invariant
experiment with the [full joint laws and historical counts](kingston-joint.json).
[Tests](../../../tests/scripts/test_kingston_joint_box.py) cover parity, faulty assignment,
capture windows, independent variance calculation and submission refusal.

```sh
python3 scripts/kingston_joint_box.py --check
python3 -m pytest -q tests/scripts/test_kingston_joint_box.py
```

### What pairing adds

For each arm the two-input X interferometer above loads its vectors separately. They share
the same classical residual, so the arms are not independent astronomical observations.
In order of increasing classical bit index the four cosines are center +0.39836,
shift −0.99350, orthogonal 0 and reference +1. This is a time-shift control with a negative
overlap, not a measured transit or a second target. Four classical dot products suffice.
For a bit word indexed from zero let S_j be +1 on a zero bit and −1 otherwise. With ideal
product loads the probability of a word is the product of (1 + S_j cosine_j)/2 over j.
An independent assignment channel replaces each cosine with offset plus gain times cosine.
The eight-wire state vector agrees with the ideal 16-cell law within 1e-9.

The role order stays fixed in the classical register. Rotate the edge list
(151,138), (109,118), (67,66), (53,52) left by zero through three places. Each role visits
every edge as selector and data, with each selector staying on the first wire of its edge.
This rotation samples four directed primary pairs, not all ordered pairs. Read each placement
on its own. Pooling across placements can manufacture correlation. Preserve all shot words
and the full 16-cell histogram in integer order with center least significant. A common
permutation of shots preserves the histogram. A different permutation on one wire destroys
its meaning. For example, equal counts on words 0 and 3 versus 1 and 2 give identical
single-wire distributions but opposite primary parity.

With A and B the center and shift signs, report C = mean(AB) − mean(A) mean(B).
The per-shot variance of (A−B)/2 is (2−mean(A)²−mean(B)²−2C)/4 under the joint law.
Separate independent reads at the same number of samples per arm remove the −2C term.
This is an observation-level comparison. Serial dependence changes the variance of averages.
The single-selector schedule cannot recover mean(AB). The paired schedule measures it,
without identifying whether a deviation comes from preparation, gates, readout, history or
a mixture of changing product distributions. A positive C reduces variance and a negative
one increases it. The extra selectors provide within-word checks, not a guarantee of precision.

### Controls and a limit on the primary question

In the first mapping independent assignment predicts means 0.39974, −0.97552, 0.01001,
0.97949. Add a flip of each primary sign with marginal probability p = 0.08. If the
probability of flipping both is b, the means scale by 1−2p and the induced covariance
from a product input with means x,y is 4xy(b−p²). The following are exact model values
rounded for display. All three channels retain readable signs and identical marginals.

| Additional flips | b | C | Variance paired | Variance separate |
| --- | ---: | ---: | ---: | ---: |
| Independent | 0.0064 | 0 | 0.30394 | 0.30394 |
| Shared | 0.08 | −0.11480 | 0.36134 | 0.30394 |
| Mutually exclusive | 0 | 0.00998 | 0.29895 | 0.30394 |

Shared flips pass the covariance threshold. Mutually exclusive flips escape it.
Copying the center bit onto the null models a readout crosstalk fault and violates the null
check. Swapping primary labels or replacing the word by uniform bits fails the sign checks.
Other faults can preserve all these summaries. None of the models estimates physical crosstalk.

At fixed means x,y, nonnegative binary cell probabilities force

    −1 + |x+y| − xy ≤ C ≤ 1 − |x−y| − xy.

At the predicted assignment means the four intervals in placement order are
[−0.03427, 0.01469], [−0.06140, 0.02644], [−0.04367, 0.01883] and
[−0.03272, 0.01431]. Only the second permits |C| above 0.05. The shifted arm is almost
deterministic. The injected shared fault moves its marginal away from saturation, explaining
why that control can trigger. These bounds apply at the stated means, not all finite samples.

### Historical comparison and decision

For the same eight historical PUBs as the block audit, use the rightmost bit from each of
g0_r0_c through g0_r3_c at the same retained shot index. The replica layout in the
[record](../../../results/live/2026-12-30T021736.623400Z/record.json) identifies these selectors.
For example, [PUB 78](../../../results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/pub_78.json)
has all four scheduled capture starts at 1726 dt. Across the eight, starts match within
each circuit at 1416 or 1726 dt, with length 325 dt. This is intra-circuit compiler timing,
not a chronological shot trace. Conditional on retained cross-register shot alignment, the
largest absolute empirical covariance across 48 pairs is 0.035286 on 67 and 53 in PUB 78.
The upper triangle is stored in row-major order. This retrospective maximum is neither a
calibration bound nor a test on the new circuits.

Each prospective placement uses 24 SX, 32 RZ, eight CZ and four measurements at depth 14
with a common barrier. Physical instruction membership is checked on the retained Target.
The barrier expresses intent but does not prove synchronized capture. Four placements at
1024 shots give 4096 shots and 32768 CZ applications. Under independent shots the union
bound 32 exp(−N epsilon²/2) gives epsilon 0.12555 at 99 percent for all 16 means.
This does not calibrate the covariance threshold. Counting all eight reset proxies and
operations serially gives 27752 ns per shot before the 250 microsecond delay. Five seconds
fixed plus the prior chunk residual prorated over four PUBs gives 6.21087 s or 0.10351
standard RU under the stress assumptions. Neither is an enforceable billing bound.

**Decision: do not run.** There is genuine extra information in the joint law but the
prespecified discriminator is insensitive at three nominal placements. Historical data already
support a descriptive same-index screen. No claim of hardware advantage, timing independence,
phase localization or astronomical validation follows. The remaining read-only dependency
is an authenticated current ISA and measurement schedule for these exact layouts with
classical bit mapping, common integration windows, aligned raw shot semantics and matched
simultaneous versus isolated assignment calibration including uncertainty. A marginal Target
alone cannot supply the latter. Without these records the live ceiling stays zero. No new
calibration job or provider call is part of this audit.
