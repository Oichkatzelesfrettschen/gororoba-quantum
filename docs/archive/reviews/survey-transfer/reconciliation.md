# Review of survey transfer

The [brief](brief.md) covers the [measurements](../../../evidence/tess-tglc-star-model/survey-transfer/RESULT.md).
The tier reader selects T3 for hard numerics and size. The acting
assessment at 03:03 UTC on December 29, 2026 precedes the independent
reports on ad4451283. It identifies shared references, repeated photons,
weight interpolation, the disk coordinate reflection and dependence of
the rank on sign symmetry. Public source and results form the review
inputs. The raw archive remains outside the review.

Gemini Neon high times out without a report. The alternate allowance
is empty. Beam Contributor high times out. The Iceman Contributor
high variant is unavailable.
The default Iceman Contributor and Big Pickle runs also time out.
The free static pass receives the same source and claim inventory
inline. The manifest, scripts and images receive a separate replay
on the pinned compute environment.

## First review

DeepSeek Flash free times out. Muse Ember free high reads ad4451283.

1. **PS1 holes.** Confirmed. Replacing missing pixels with zero before
   smoothing can admit a hole. Require all 21 by 21 pixels to be
   finite at each contributing interpolation node. The score calculation
   retains the same weights on complete footprints.
2. **Mixed interpolation.** Confirmed. A spline numerator and linear
   information can gain against the starting point without improving a
   matched model. Fit a second objective with linear interpolation for
   both surfaces, score every held band under those fits and cross-score
   the mixed solution. Retain the mixed result as a sensitivity test.
3. **Color aggregation.** Partial. The original code takes a median per
   sector per band and an unweighted median across valid rings. It
   cannot weight rings by their pixel counts. Individual color ratios
   can still differ. Require positive flux on both ends of each diameter
   in every band for a second estimator, then take a median within
   each ring and across rings.

Commit 5d40af585 resolves all three findings. The additional footprint
criterion excludes zero sites from the two screened strips. The matched
objective falls by 6.80, 10.17 and 11.33 at the mixed optima. Seven of
18 aperture and geometry combinations change at least one color sign.
That commit also applies the east reversal with reflected PA, compares
disk fits across three geometries and checks every conditional variance
against enumeration. The original gas values remain identical.

The pinned replay takes 22.53 seconds including Python startup and
the wrapper on the revised code. It reproduces the scientific outputs
and the direct imports. The blank annulus, zero norm, invalid flag
counts and invalid target checks all reject. Missing selected test
coordinates remain unsupported. An east displacement outside the
stamp yields a withheld comparison.

## Second review

The second brief includes the revised source, records and prior
dispositions on 5d40af585. Hy4 Flash, Flint, MiMo and Nemotron
Lightning time out on the free route. An unavailable high variant
runs at its default effort when the launcher permits it.
Nemotron Super VL times out on that route. NVIDIA Nemotron 3.5
Super VL 120B A12B returns a report through the public trial endpoint.

1. **Mirror crash.** Refuted. The proposed explanation reverses only
   east. The source also sends θ to −θ. Substituting both changes
   gives east = u sin θ − v cos θ and north = u cos θ + v sin θ.
   These are exactly the original sky coordinates at −φ before the
   common WCS projection. Both tolerances pass the real replay for
   all nine geometries. Keep the numerical assertions.
2. **Selector isolation.** Partial. The implementation intentionally
   reads only the training band to choose the index. Selecting on the
   held band would introduce leakage. One invariant index alone does
   not establish that the sign test can expose leakage. Compare every
   index and every signed score, including unsupported positions, and
   require a deliberately mixed selector to move on the same grids.

## Acting reconciliation

Fix f30f87d87 exercises both directions and preserves the recorded
green scores byte for byte. The positive leakage control changes at
least one index in each direction. It tests the selection function
after construction of the score surfaces. The prior remains shared.
The acting reconciliation follows the Advisor procedure. The two
independent reports use different model families. The retained evidence
supports cross-observatory recovery on opened data. It withholds
absolute disk depth, a transferable green displacement and qualification
of the whole search.
