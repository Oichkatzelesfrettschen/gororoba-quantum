# TESS detector selection

The T3 assessment on 2026-12-28 precedes both independent reports.
The [brief](brief.md) gives the scope. Each reader requests fixes.
The acting review uses the Advisor reconciliation procedure.

| Reader | Commit | Dispatch brief SHA-256 |
|---|---|---|
| Neon High | b8c1903b28ce2f4152913d16448d69a49046882e | 4ddab42a98279da4104ce60ecb27ff9447d4a102a4482492833fe26f486fa014 |
| OpenCode Zen Iceman free | adf4563617998b09e9df85f432299236858198b6 | 7cf5964f09257c15d21b9c26ae414c7f1002d297746d8255618d1c2bb4f04c39 |

Concurrent changes in shared Git tracking metadata trigger exit 5 after
the first report. The detached checkout stays clean at the recorded
revision. The acting review checks every finding. Free DeepSeek Flash,
Muse Ember and Hy4 Flash return usage limits. Iceman lacks the high
variant and completes at its supported setting. These attempts supply
one second report. The acting review includes the concurrent changes
from b089756145dabde6b6b2c7f5f45321194eb0b146 in
7517af7295c4bc1e4d70be76d7642ae5b80934b9, tree
5b4f59c3dff551a87e9549458dc416b0e68b9468. Only the evidence directory
README changes on both branches.

The resolved CPU run covers nine modules with 188 passes, seven device
skips and four audit tests deselected. The separate synthetic uniformity
audit passes on b8c1903b2 in 590 seconds. The table generator reproduces
counts.tsv, cells.tsv and subsets.tsv byte for byte. Neither test
establishes calibration on real backgrounds. The threshold remains
unqualified. Iceman also suggests testing the far-shell excess at
equal valid-time support through the orbit gap. The window comparison
in support.tsv measures common pixels on sampled time series. A test
of the distribution of maxima needs a new matched blind pass.

## F1 Hidden masks

Acting review, high. In selection.py, a masked last control value could expose underlying data. A masked input yielding rank 0.05 refutes complete support.
## F2 Rotation cardinality

Acting review, medium. Duplicate labels can make a five-entry grid appear to have four values. Check the axis length and distinct count separately.
## F3 Repeated orbits

Neon, high. The narrow pixel injections at two fluxes can supply two finite widths from orbit 2717 alone. Check distinct qualifying orbits per sector.
## F4 Choice scale

Neon, medium. In selection.py, a large-scale statistic can dominate a raw detector maximum. Test a scaled and an unscaled score on the same synthetic array. Distinguish low power from invalid complete-null ranks.
## F5 Training overlap

Neon, medium. Check whether a training CCD can enter the ranking controls by identifier or as a relabeled copy. Validate a disjoint case too.
## F6 Shell support

Neon, medium. In blind_search_ccd.py the 64-sample requirement can admit pooled moments even if each shell has fewer than 64 samples. Check both a sparse and a supported field.
## F7 Replay coverage

Neon, medium. Check the historical script against both completed five-pixel fields and compare generated counts, cells and subsets with retained tables.
## F8 Core spread

Neon, low. Check the upper end of the simulated camera 1 CCD 3 core spread against phase.tsv.
## F9 Spatial gain hypothesis

Neon, exploratory. Apply the observed core RMS envelope to the first simulated field. Test whether matching core amplitudes also restores tails near missing pixels and preserves the masked lag product to 0.01.
## F10 Reduction to four singles

Acting review, medium. In combinations_of_scores the mean and extrema cannot enlarge a positive maximum. Try negative data and a signed generalized least squares extrapolation before discarding other choices.
## F11 Missing shell admission

Iceman, medium. Removing a nonwinning shell from the reversed tables could leave a negative infinite threshold if the reduction runs. Check upstream validation in admit_cmd.
## F12 Missing shell test

Iceman, low. Determine how many rows the synthetic fixture supplies per shell. Repeat the removal on a multirow fixture.
## F13 Interpretation of the fitted cuts

Iceman, medium. Determine whether the retained model probabilities include the full choice family. Identify the coverage boundary for each probability.

## Acting reconciliation

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | confirmed | A masked tensor admitted 0.05 before the check. Direct and nested masks now raise. | Fixed in adf456361 with positive and negative controls. |
| F2 | confirmed | Five entries with a repeated label passed the set check. Both invalid axes now raise. | Fixed in adf456361. Four-by-four independent rotations still cover all 16 cells. |
| F3 | confirmed | Both qualifying retained rows use 2717. A test with two distinct IDs but a missing sector width qualifies only the other sector. | Fixed in adf456361. Quantiles describe recovered rows and cannot certify general shape coverage. |
| F4 | confirmed | The synthetic candidate moves from 0.95 raw to 0.05 with frozen choice scaling. This is a power example. | adf456361 adds optional training and keeps the raw default. Prespecify the transform. |
| F5 | confirmed | The new tests reject a shared ID, a relabeled copy and observation reuse. | adf456361 checks supplied training CCDs. Upstream independence remains a design requirement. |
| F6 | confirmed | A radius-two window pools up to 100 samples across shells but only 25 per shell. Both variants now mask it. | Fixed in adf456361. A supported test retains the pooled second moment. |
| F7 | confirmed | The sensitivity script now reads all 12 primary field-width pairs plus two historical controls. Three aggregate tables reproduce byte for byte. | Fixed in adf456361 with whole_detector_counts.py and explicit input paths. |
| F8 | confirmed | The recorded upper end is 0.008773153. | adf456361 rounds it to 0.0088. |
| F9 | falsified | One fitted draw per field still misses the observed pixel tail in all three. On camera 1 CCD 4 the masked lag changes by -0.02497. | Reject this core-only repair. A separately fitted mask model would need fresh validation. |
| F10 | falsified | Negative input needs zero. A signed triple can exceed all singles. The tests exercise both exceptions. | adf456361 derives the five remaining signed choices and preserves the full family. |
| F11 | falsified | In blind_search_ccd.py the only admission call to shell_maxima follows _peaks. It checks finite scores, label range and all four reversed labels per core. Removing shell four on one or all cores fails before thresholds.tsv exists. | Keep the reduction and its caller guard. Multiple peaks per shell are expected. |
| F12 | falsified | AdmitShellTests.build supplies exactly one reversed row per shell per core. Removing the last deletes all of shell four. An independent replay with two rows per label also rejects both incomplete cases. | Keep the regression. Both complete fixtures pass. |
| F13 | confirmed | model_p is the upper tail of an individual fitted maximum. The subset split accounts for the chosen widths alone. | Preserve the explicit limits in spatial-phase.md. These tables cannot set a joint discovery threshold. |
## New findings
None.
VERDICT: proceed
