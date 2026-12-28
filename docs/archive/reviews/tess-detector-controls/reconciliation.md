# Detector and sky calibration findings

The acting assessment at 17:54 UTC on December 28, 2026 precedes the
independent reports on dd782589b. One field supplies a conditional
comparison for one motion. A known match supports a positive veto.
The test phase uses measured light. A weak line can leave the direction
undetermined. Catalog initialization and a shared camera restrict the
two extrapolations. Both replay outputs match and 95 tests pass.

The [brief](brief.md) covers public inputs only. Gemini Neon high,
Sonnet high, Iceman, Nemotron Lightning and Iceman Contributor time
out before a verdict. Big Pickle and Flint reach free limits.
The two completed reads use free routes.

OpenCode Go Beam Contributor high reads dd782589b and recommends
proceeding. F1 through F6 check that report against the source. F2 and
F3 correct the reader's descriptions of the holdout and the signs.
NVIDIA Nemotron 3.5 Super VL 120B A12B reads the same head, confirms
both distinctions and requests three changes (F7 through F9). F8
survives. Commit 9c3091caa corrects the count and clarifies the
reference statistic, force models and replay directory. The seven
Boolean comparisons in the replay pass on the archived JSON.

The acting review applies the Advisor checklist to the nine claims.
The ruling covers the measurements and preserves every qualification
in the [results](../../../evidence/tess-tglc-star-model/detector-controls/RESULT.md).

The hosted Codex review completes on c9837b746 at 18:41 UTC with
zero findings. The documentation change at a12c4b4dd adds the map
entry and the supplementary observation tests for F2. The acting
check compares the MPC station constants, the 17 later CCD positions
and both circular starts against the reported medians. An isolated
input directory containing just the two ADES files and observatory
list reproduces the circular fit summary byte for byte. Those
checks extend the original date split. The original drivers, tests
and JSON retain their reviewed bytes. The combined tree with main
at 83fdb6752 passes 115 tests including phase transfer.


| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | confirmed | sign_maxima enumerates the same ordered group on every slice. The partition fixture reproduces the unsplit maxima. One field supplies all 512 assignments. | Keep the conditional rank and withhold survey qualification. |
| F2 | falsified | sky.py filters by station before the year split in observed. F51 has 84 and 28 observations. I41 has 37 and nine. | Retain the date split and the cross-observatory limit. |
| F3 | falsified | An observed wavelength retains its velocity. Exchanging sides permutes the velocities and negates the difference of medians in spectral. The reversed spectral fixture exchanges the peaks. | Retain the redshift convention and the weak-line exclusion. |
| F4 | confirmed | stars gives both models the same measured phase. The checkerboard excludes training stamps across a five-pixel guard on each side. | Restrict the comparison to shape at a supplied phase. |
| F5 | confirmed | Replaying both measurements at 9257eba02 reproduces both records byte for byte. The two input manifests bind the detector and archive. | Keep the records and distinguish reused visits from new observations. |
| F6 | confirmed | The two step sizes agree within 1e-10 pixel. The larger external error reaches 0.00323 pixel with explicit giants. | Report integration sensitivity separately from sky error. |
| F7 | falsified | sign_maxima places the identity first. For blocks (1, −2), the scores are −1, 3, −3, 1. The observed upper rank is 3/4. Selecting the largest sign score changes it to 1/4. | Keep the identity reference in scan and specify the translation maximum. |
| F8 | confirmed | sky.json gives lower band_zenith east mean squared errors on indices 0, 1 and 3 alone. | Correct the count and check all seven comparisons in 9c3091caa. |
| F9 | falsified | sky.py takes the central result from seasons.sky and sums separate force vectors in ode. | Preserve both columns and name both propagators. |
## New findings
None.
VERDICT: proceed
