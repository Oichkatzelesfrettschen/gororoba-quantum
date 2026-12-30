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
