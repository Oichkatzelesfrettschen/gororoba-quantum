# FS-4 v2 on sector 19: an absolute-scale calibration

Status: closed, owner decision of 2026-12-23. Class: computed, on retained tables.

## Statement

On sector 19 CCD 3 and CCD 4, the FS-4 v2 predicted score (an injection-calibrated, per-core prediction of the forced score
of an unrecovered known body) predicts the forced scores within the P-core margin of a single constant rescale of the v1
prediction: v2's rms error is 1.018 times the constant rescale's on CCD 4 and 0.925 times on CCD 3, above the rule's 0.8.
The P-core rule of the draft FS-4 v2 prediction reads "holds" on both CCDs, so the core term adds little and the v2 pass
narrows to an injection-calibrated absolute scale. That reading describes sector 19 and tests nothing: the draft
(`docs/archive/reviews/fs4-v2-scale-calibration/draft-prediction.md`, sha256 0e0e406801b1, 2026-12-21) set its
thresholds with these sector-19 values beside it. The test is the fresh-sector run the draft specifies, which has not
run. v1 stays the registered FS-4 prediction, and no v2 code lands.

## Mechanism

v1 predicts 13.72 x 10^(-0.4 (V - 21.271)). v2 replaces the coefficient with the response of the body's 256-pixel
core: the mean of peak_score / factor over that core's flux injections at factor 1 or more, at least two per core, in units
of 0.91 e/s. If the forced-score shortfall came from where a body sits on the detector, the per-core response would follow
it. The observed shortfall is instead a common factor: the CCD 4 population slope of forced_exact on
10^(-0.4 (V - 21.271)) is 5.323 over its nine fit bodies, which is 0.388 of 13.72. v2's slope sits near 1 on both CCDs
(1.085 and 1.184) while the core response barely follows the shortfall (r 0.249 and 0.051), so the absolute scale carries
v2's pass.

## Computed values

`"$PYTHON" docs/evidence/tess-tglc-star-model/fs4_v2_scale_check.py --check docs/evidence/tess-tglc-star-model/fs4-v2-scale-check.json`
recomputes every value from the inputs below. The scored set holds bodies with no FS-1 verdict, v1 from 3.5 to 15, a
Horizons offset of 10 px or less and a core response; the fit set holds bodies with v1 at 15 or less, without the anchors
(2010 WD81) and 470443.

| Quantity | CCD 4 | CCD 3 |
| --- | --- | --- |
| scored bodies | 5 | 4 |
| v2 slope through the origin, with 1/sqrt(sum p^2) | 1.085 +- 0.158 | 1.184 +- 0.216 |
| median forced_exact / v2 | 1.069 | 1.354 |
| rms error, v2 | 0.773 | 2.174 |
| rms error, 0.388 x v1 | 0.759 | 2.351 |
| fit bodies | 9 | 14 |
| Pearson r, forced_exact / F(V) against core response | 0.249 | 0.051 |
| P-core | holds | holds |
| copies at factor 1 or more with a blank peak | 9 | 0 |
| cores left with fewer than two finite copies | 1 | 0 |
| scored or fit bodies without a core response | 0 | 0 |

P-core holds on a CCD when v2's rms error exceeds 0.8 times the constant rescale's and r is below 0.5; both hold on both
CCDs. The v1 deep ratios on CCD 4 are 0.346, 0.351 and 0.429, inside v1's registered 0.25 to 0.85 range
([in-grid-forced-scores-results.md](in-grid-forced-scores-results.md), FS-4).

The values agree, to the three decimals printed there, with those of the draft FS-4 v2 prediction, which separate code
computed before this script existed; `tests/test_tess_fs4_v2_scale_check.py` holds them as fixed constants. The script's
self-test is the control: a synthetic sample whose forced scores follow the core response reads "against", and
one whose scores vary apart from it (r -0.478) reads "holds". Replacing either half of the rule with a constant fails
`tests/test_tess_fs4_v2_scale_check.py`.

## Inputs

| File | sha256 prefix |
| --- | --- |
| `in-grid-forced-scores/fixed-exclusion/forced-scores.tsv` | 68a96e32eb82 |
| `blind-s19-ccd-stage3/injections-flux.tsv` (CCD 4) | 4223cdb0e53f |
| `blind-s19-ccd3/V4/injections-grid7.tsv` (CCD 3) | b3f80af336cd |

## What would overturn it

A sector whose scale was not fitted, where v2's rms error sits at or below 0.8 times the constant rescale's and r reaches 0.5
or more, reads "against" and reopens the core term. That fresh-sector run (injections, forced scores and a QRNG draw on an
unread sector) and the forced copies of known flux on each deep body's own track were not run.

## Limits

- Nine and fourteen fit bodies and five and four scored bodies bound every number above; a median of four or five ratios
  moves with one body.
- The 0.91 e/s unit rests on (2010 WD81), a detected body.
- The unit noise of a forced score (1/sqrt(sum p^2)) is a hypothesis.
