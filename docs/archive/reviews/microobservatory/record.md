# MicroObservatory photometry review

The [analysis](../../../evidence/microobservatory/README.md) distinguishes
measurement, a constructed control and a roadmap. The review covers the
source and tests against d44ea69cc, at T3 for numerical work and size.
The pre-review assessment at b196d5755 checks the two target log ratios
independently from the retained counts, verifies the sign identity and
rejects complete sky isolation by pixel enumeration.

The first brief asks for the four drops and counts, a failure of the star
comparison, and defects in the reader relative to its contract. The second
asks whether the revised checks answer each finding and whether the
measured and simulated claims stay separate. Both restrict inputs to the
optical module, its aperture dependency, tests and derived evidence. All
readers use the same observations. Recomputing a statistic checks the
calculation only.

Gemini 4 Neon high reproduces the primary calculation on b196d5755.
An unrelated branch tracking change invalidates the wrapper check on that
run. The successful follow-up on bbc03d604 reproduces both aperture
calculations with maximum reported difference 1.1e-16 and returns proceed.
DeepSeek V4.1 Flash free at high effort checks c7b410a53 after the
first dispositions. It reproduces the 680-pixel union in the constructed
test, the 42 changes of target area and the three simulated drops.
It returns proceed with two additional observations. The acting
reviewer reconciles both reports against the code and data.

The T3 review starts at d44ea69cc. The initial brief requests an independent
contrast calculation and challenges the FITS contract, stellar identities
and detector support. Gemini 4 Neon high reads b196d5755 and reproduces
all four drops and the support counts. A concurrent change to another
worktree's tracking entries invalidates the wrapper verdict. The detached
head and tree stay fixed. The findings below include that partial report.

## F1 FITS validation and test coverage

Neon, high. The b196d5755 reader in tess.microobservatory.read_image
accepts Boolean scaling. A one-dimensional image can raise KeyError.
A complete synthetic night and malformed-card controls distinguish
the error from the separate question of data quality.

## F2 Detector support and sky contamination

Neon, medium. The suggestion that contamination under half the annulus
preserves the median needs a counterexample check. The separate width
and vignetting concerns apply to detector_support. Check footprint
overlap and whether a static response can pass the comparison rule.

## F3 Reference reversal and anchoring

Neon, low. The directed fractional check in contrasts can change when
A and B swap. Test the 0.900 and 0.908 ratio construction in both
directions. Inspect whether the reference centroids or initial estimates
define translated boxes, and limit registration claims accordingly.

## F4 Directed diagnostic regression

Neon, low, bbc03d604. The first order test checks the log decision and
ensemble estimate only. Deleting the directional result still passes.

## F5 Incomplete records and duplicate exposure

DeepSeek, low, c7b410a53. The InputTests cases lack a truncated
record and a duplicate card. Truncate padding by one byte and supply two
exposure times. Require explicit rejection before counting the frame.

## F6 Residual reference

DeepSeek, low, c7b410a53. The aperture sensitivity paragraph could
refer to either comparison. Check index 3 against index 0 on frame 71.

## Local adjudication

The last two changes in 48b103d05 identify the plotted reference and
test the FITS record boundary and exposure card. The 22 targeted tests
and 10 subtests pass on Python 3.14.10 with the pinned NumPy 2.5.4.
The tests cover test_microobservatory.py, test_tess_archive_pixels.py
and test_tess_ptf_pixels.py. The archive replay matches the original
measurement record including the two order checks, SHA256
5a41699605f2fb21a5545ffa43da9a990fe466bb50ccd42fa670aa56ae8149eb.
Pinned formatting, lint and type checks pass on the four Python files.
The ruling applies to the offline analysis. Hosted review and repository
admission remain separate.

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | confirmed | Five failures include a missing axis and three Boolean cards. The other failure is F3. | Fixed in bbc03d604. The FITS tests cover clipping, geometry, scaling, band, numeric cards and a complete 30-frame ZIP. |
| F2 | falsified | One replacement changes median(1,2,3) from 2 to 1. A breakdown bound does not imply invariance. | The width follows the enforced 650-column format. The shared disk geometry and tests in ffa4188d8 and the camera constants and vignetting limits in bbc03d604 retain the position confound. |
| F3 | confirmed | The reverse discrepancy exceeds 10% and the forward discrepancy is 9.2%. | Fixed in bbc03d604. Both orders give the same log decision. The directed diagnostic remains for replay. Fixed translated seeds preserve the aperture definition. Rotation needs a separate model. |
| F4 | confirmed | The reversal fixture lacked the legacy flags. | Fixed in c7b410a53. Both directed flags now have assertions and the test passes. |
| F5 | confirmed | Removing one padding byte raises an Astropy warning under the strict test runner. | The reader rejects a partial 2880-byte logical record directly. The duplicate exposure mutation exercises the existing unique-card gate. |
| F6 | confirmed | Frame 71 gives -0.07332 in column 3 and -0.07098 in column 0. | The text explicitly names the geometric reference. |

## Matched darks and independent transit timing

The review at 2d5c1b9cc tests whether spatial subtraction, shared clocks
or modeling assumptions can account for a stated result. The brief
requires an independent numerical check from the retained records,
a source location, a falsifier and a remedy for each material finding.
The first read checks date separation, the fixed geometry, the shutter
convention and whether the errors measure instrumental calibration.
The reciprocal dark tests reuse four exposures. The independent numerical
checks in [the timing analysis](../../../evidence/microobservatory/TIMING.md)
use the same site and cadence assumptions as the fits.

Neon high times out after six minutes without a report. The detached
checkout retains the same commit and a clean status. The substitute
readers use the free Iceman and Beam routes. The review covers optical
data and derived measurements only.

The focused Python 3.14.10 run covers test_microobservatory.py,
test_microobservatory_transit.py, test_tess_archive_pixels.py and
test_tess_ptf_pixels.py. It passes 30 tests and 10 subtests. The pinned
format, lint and type checks pass on ten Python files. The two offline
replays reproduce timing.json and darks.json byte for byte. The original
cecilia.json digest stays fixed.

Iceman at 2d5c1b9cc reproduces the first TESS depth and timing offset
and the dark scatter table. The input binding of the independent
calculations is incomplete. Confirmed. Commit 2154b336e retains both
commands, package versions, the DE421 and frame digests, the comparison
array digest and measured residuals. Both numerical assertions pass.
The review identifies the shutter and cross-epoch dark boundary as
explicit limits. The timing fit uses the original uncorrected counts.

Beam at 2154b336e reproduces the first transit and the period across
832 cycles. The acting review resolves three findings at ed041611e.

| Finding | Disposition |
|---|---|
| Shared clock inputs limit the independent check. | Confirmed. A 30-second shift moves the long-baseline period by 0.036 seconds. The conditional endpoint error gives 0.248 seconds. The 1.04-second first TESS offset lies within its 23.45-second standard error. |
| The sky control leaves multiplicative response open. | Boundary. The analysis explicitly limits the procedure to an additive correction. The matched dark and flat requirements remain in force for calibrated 2017 photometry. |
| Visit errors differ. | Confirmed. Inverse variance weighting moves the sector period by 0.94 seconds. Equal weights reproduce the original clock. A direct weighted deletion matches the leverage calculation. |

## Transit computation and compiler dispatch

The T3 brief covers numerical reuse, import validation and process
launches. It asks each reader to challenge the quadrature and import
boundaries, the registry's independent check, the scope of compiler
measurements and the published clock comparison. It requires a
recalculation, source location, counterexample and repair for material
findings. Both readers receive public sources only.

The initial assessment at a41cd0588 confirms the order of the binary64
products. It treats the prior and changed JSON as an equality test,
keeps timing conditional on a stable source tree and rejects a claim
of a reliable wall-time improvement from three pairs. The original
code fails the cache, deferred-import and single-scan tests. The static
review compares the code with the paired runs and retained measurements.

Gemini 4 Neon high reads a41cd0588 and returns fix first. It recovers
the +5.07 second difference and both replay medians. The acting
reviewer checks each finding against the source.

| Finding | Disposition |
|---|---|
| N1. The in-basis batch pays startup costs. Aer checks the input and the probe never exercises SABRE. | Fixed in 0e680adae. Each of 20 compiled outputs must contain the expected CX expansion of SWAP. Aer checks a compiled output. The worker file drops the untested SABRE option. The trial measures dispatch during basis translation. |
| N2. Wall-time spread exceeds the precision suggested by the table. One register trial and missing samples weaken the comparison. | Fixed in 0e680adae. The runbook rounds medians, lists paired samples and adds three register pairs. The CPU speedup in the model leaves end-to-end wall time uncertain. |
| N3. Eager constants imports and omission of the generation check can evade the tests. | Fixed in 0e680adae. A fresh interpreter checks both package roots. A noncanonical prior mapping must fail before writing. Injecting an eager Astropy constants import and removing the generation projection check independently fail their respective tests. |
| N4. A direct Gauss control and a NumPy Boolean probe strengthen the cache test. | Fixed in 0e680adae. Both transformed arrays match a fresh rule exactly. The Boolean order raises. Five profile orders also match the uncached implementation during the paired run. |

The second brief adds the dispositions and the angular separation
calculation in 8b61ba99f. The free Iceman route lacks a high variant
and reports a usage limit at default effort.
The free Big Pickle route gives the same two responses. The model
catalog lists zero input and output prices for the public review routes.
The review excludes paid fallbacks.

The Linux run passes 32 focused tests with ten subtests and 64 register
tests. Pinned Ruff format and lint and mypy pass. The register regenerates
366 rows with identical mappings, pins and observed versions. The only
JSON changes are five roles and the generator digest.

A direct comparison with the uncached integrator uses 1,001 uniformly
spaced separations from 0 to 1.3 plus 0, k, 1 − k and 1 + k at k = 0.15
and limb coefficients (0.4, 0.2). Orders 4, 16, 32, 64, 128, 6, 8,
10, 12, 14, 18, 20 and 4 give identical bytes on both paths. The cache
retains eight entries and misses on the final 4 after eviction.
The [clock and field checks](../../../evidence/microobservatory/TIMING.md)
identify the known transit and bound the comparison-star separations.
Astropy places both the adopted and catalog positions in Andromeda.
Their separation is 0.0285 arcseconds.

The Iceman contributor reader times out without a verdict. Beam
contributor at high effort reads 0e680adae and returns proceed. Its
separation ranges and the 0.01361 second serial median match the
measurements. That median covers compilation of 20 circuits. The
one-shot simulator check runs outside the timer.

Beam requests an independent partial-overlap control. The existing
uniform-disk test covers complete overlap and contact, while the
higher-order check shares the integration code. The new test sums two
circular segments at 299 separations from 0.851 to 1.149. The common
chord sits at x = (1 + z² − k²)/(2z) from the stellar center and
y = (z − x)/k in planet radii from the planet center. A segment of
a unit disk has area acos(x) − x√(1 − x²). Weighting the second
segment by k² and dividing the sum by π gives the uniform loss.
At k = 0.15 the maximum absolute difference is 6.29e-14 against a
preselected 1e-10 limit. The final focused count rises to 33 tests
with ten subtests. Limb darkening still needs a separate check,
provided by the batman comparison in the timing analysis.
