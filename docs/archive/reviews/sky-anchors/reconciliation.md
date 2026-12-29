# Sky anchor review

The [brief](brief.md) covers the [measurements](../../../evidence/tess-tglc-star-model/sky-anchors/RESULT.md).
The change takes T3 for hard numerics and more than 300 changed lines.
The acting assessment on December 28, 2026 at 21:14 UTC precedes
the external reports. It identifies selection on measured peaks,
a training-dependent translation, incomplete ephemerides, reflection
symmetry, short-arc forecast errors and shared observatory systematics.
Only public material enters the reviews. The original archives stay
outside the review inputs.

Gemini Neon high and Sonnet high time out on 33837cac3. Concurrent
branch tracking changes affect the shared configuration. The detached
head and files remain unchanged. Iceman and Big Pickle reach free
limits. Iceman Contributor and Beam Contributor reach the time limit
without a verdict on that pass. Those attempts supply no findings.

## First report

NVIDIA Nemotron 3.5 Super VL 120B A12B reads the supplied excerpts
from 33837cac3 over the free public route and requests fixes.
The following dispositions check each finding against the source.

1. **Plate intercept.** Fixed in 62dfeaaac. A fitted intercept absorbs
   a common displacement. The amended result distinguishes the raw
   WCS from a trained plate. The frozen test counts unsupported
   reference positions as misses. A 0.6-pixel shift of test coordinates
   after training raises both medians above 0.60. This tests transfer,
   leaving a common Gaia zero-point error unconstrained.
2. **Horizons columns.** Fixed in 62dfeaaac. Verify the entire CSV
   header, row width and units before reading the two uncertainties.
   A swapped header raises ValueError. All six archived headers place
   RA_3sigma and DEC_3sigma at zero-based indices 5 and 6. For 2002 VD95
   the first row gives 4.44530E8 and 177605575 arcseconds. The original
   bounds reproduce byte for byte. The claim that correcting the
   columns admits other objects fails. The proposed 3,600 arcsecond
   sanity cut would discard evidence of unusable extrapolations.
3. **Pole ambiguity.** Boundary. The two poles and depth requirement
   already appear in depth.json and RESULT.md. A population of
   positive velocity signs relative to a projected axis cannot
   determine which half of the disk lies nearer.
4. **Short arcs.** Fixed in 62dfeaaac. Both two-observation samples
   now explicitly abstain. Every emitted fit passes rank six. The
   outer-station error rises from 0.190 to 0.250 arcsecond in the
   last two XV50 fits. The record withholds monotonicity and
   covariance coverage.
5. **Visit support.** Boundary. The 3.977 score lies below the
   predicted 4.243. Every night omission exceeds the specified 2.5,
   including the minimum 3.149. The 19 extra positions in the nightly
   comparison lack complete exposure support. The additional test
   in a40605543 changes whole-night signs and reports both ranks.
   Neither comparison supplies independent empty fields.
6. **Sign order and imports.** Fixed in a40605543 and 62dfeaaac.
   The existing reduction enumerates products while the reference uses
   bit shifts. A direct comparison with simulated Hadamard maxima
   also passes for 273 real columns. NumPy remains the search method.
   The first excerpt lacks imports.py, which the original commit
   includes. Regeneration matches imports.tsv.
7. **Shared systematic errors.** Boundary. Separate controls test
   distinct claims. The frozen plate cannot establish the Gaia zero
   point. The station split applies to XV50 alone. The 12 red exposures
   test a later season. The depth and empty-field requirements stand.

## Second report and acting reconciliation

OpenCode Go Iceman Contributor reads 62dfeaaac on the free route
at its available default effort. It confirms the paired medians,
frozen denominator, uncertainty schema, abstentions, sign ranks
and depth symmetry. It flags the missing definition of the quality
cut in the excerpt. The source trace below resolves it. The report
recommends proceeding.

The acting review uses the Advisor checklist. The following table
covers the questions in order. A falsified row rejects the question's
proposition. The first report above lists the corresponding repairs.

1. Does registration calibrate every mover?
2. Can the coarse positions supply precise vetoes?
3. Does signed velocity determine depth?
4. Can agreement between two starts validate a forecast?
5. Do the later visits supply another observatory or color?
6. Do the translated and signed ranks test the same null?
7. Does the simulator accelerate this search?
8. Are the reported uncertainties misplaced coordinates?
9. Does a fitted intercept test the original zero point?
10. Does the flag threshold match the existing implementation?
11. Do the two-observation rows issue an orbit?

| ID | Ruling | Evidence | Disposition |
|---|---|---|---|
| F1 | falsified | core.py selects within 1.25 pixels and fits separate plates. Its odd cells hold 189 and 191 matched stars. | Limit the result to that sample. The paired control in 625323f85 checks the centroid claim. |
| F2 | falsified | The minimum nominal discrepancies for ten controls span 2.0951 to 6.4384 pixels. Only 2025 BD4 among six additional trajectories passes the uncertainty and support cuts. | Keep the two-body screen separate from the eleven precise tracks. |
| F3 | falsified | The depth flip preserves projected velocity in depth.py. The only well-populated pair of proxies has opposite signs. | Preserve both poles. |
| F4 | falsified | In arcs.json the 88-day solutions agree to 0.0058 arcsecond but miss later I41 measurements by 12.76 arcseconds at the median. | Report forecasts for a fixed later sample. |
| F5 | falsified | visits.py excludes earlier keys and counts only twelve distinct red exposures from one observatory. | Report temporal transfer and withhold chromatic conclusions. |
| F6 | falsified | visits.json reports 1 of 273 spatially, 3 of 512 with fixed location under night signs and 13 of 512 with free location. | Keep the conditional tests distinct in a40605543. |
| F7 | falsified | signs.json shows agreement on 139,776 observed scores. Warm NumPy multiplication beats both Aer batches on the separate 16-column check. | Keep NumPy in the search and Aer in the arithmetic check. |
| F8 | falsified | The sources label the two columns as formal errors in arcseconds. Their order and unit check rejects a swapped fixture. | Keep the original dispositions with the new contract in 62dfeaaac. |
| F9 | falsified | The free intercept absorbs translations. The raw medians over 192 references exceed 0.1 pixel. | Retain separate raw and frozen results in 62dfeaaac. |
| F10 | confirmed | blind_s19_ccd4_astrometry.py takes seasons.stack, which imports blind_s19_ccd3_ztf_stack.py. Its USABLE is 33554432 and its cut is strict. | State the numerical cut and its source. |
| F11 | falsified | Both rows in arcs.json explicitly abstain. Rank six applies to solutions only. | Keep the statuses in 62dfeaaac. |

The pinned replay of the resolved proposal reproduces the fixed
outputs and generated register. All 115 selected tests pass. The
offline sign check rejects an invalid center, eight blocks and
zero-norm inputs. The first and second readers use different model
families. The acting reconciliation finds the reviewed claims
supported within these limits.
