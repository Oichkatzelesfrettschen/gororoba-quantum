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
