# Response of the moving-object search

The baseline is the merged eight-season analysis (1aac5532b) and the upstream
box study (dbb5789e5, pending merge). These are retrospective controls. The
target, previous openings, 2021-25 filter failures, archive inventory, trial
geometry, old nightly scores and grid counts were visible before registration.
Any revision after a read keeps its earlier prediction and uses fresh inputs.

## Geometry and nightly light

- Hold the eight-season orbit and the 19/1/4 frame bins fixed. Predict a
  1 to 3 pixel median separation when the solar barycentric vector is omitted
  from the spacecraft alone. Adding the same origin shift consistently should
  agree within 0.001 pixel at a common epoch. Predict a smaller displacement
  from removing the header BARYCORR at fixed bin membership. Test the two
  changes separately. Compare with the historical zero-offset score of 7.70.
- Count actual support at the projected location. Group images by observing
  night in chronological order with the existing half-day rule. Hold out the
  night being tested from the fit. Use a fixed-position score and disjoint
  exposure subsets, with off-source tracks undergoing the same selection.
  Predict no single night above the 99th percentile of the maximum over all
  nights in matched control series. A rank at or below 0.01 with a positive
  signal in both independent halves contradicts this. Require at least 99
  valid control series. A forced score on a fitted orbit is descriptive only.
- Fit g and r with signed fluxes including weak seasons. Predict that projected
  refraction toward the zenith explains the westward offset better than a
  fixed detector displacement on held-out nights. Compare held-out weighted
  residual sums with matched times and stars. Inadequate color or hour-angle
  support leaves the cause open.
- For SDSS, PTF, NEWFIRM and Tautenburg, use a propagated ZTF-only ephemeris
  with all six state directions and site times. Predict no individual
  exposure exceeding the 99th percentile of the maximum over displaced
  control tracks across archives. Require covered positions, calibrated
  depth and a blind independent recovery before extending the orbit.

## Selection and false alarms

- Replay record 25 at each size with its fitted median-maximum threshold.
  Expect exactly 452, 498 and 492 listed of 768 at 15, 9 and 7 pixels.
  Report by flux and distance with 95% intervals. Pair detector cores when
  refitting thresholds. Reject any mismatch before interpreting new injections.
  Predict the 9-pixel gain remains positive when each core is omitted in turn
  on camera 1. This is a sensitivity check on the observed cores.
- Pair eight edge and eight interior cores per detector, two flux factors
  (0.65, 0.75), 33 and 60 au, zero and opposite eastward transverse
  velocities (half the local escape speed), two subpixel phases (0, 0.5).
  Keep identical sky sites across sizes and stages. Predict edge loss at 33
  au exceeds that at 60 au. The opposite sign refutes this. Report each
  stage, from star subtraction to the final follow-up decision.
- Use one population denominator per frozen policy. Compare forward yields
  under CFEPS L7 and an OSSOS resonant alternative only within measured
  support. Missing selection or follow-up probabilities leave density open.
- For core 6,7 distinguish the original 10.5 arcsec maximum track mismatch
  cut from the bound-energy condition. Predict no bound solution below
  70 au under the original cut at its original sampled distances. A single
  survivor refutes this. Map 45-72 au and the eastward 1.9-4.0 arcsec/day
  gap including their intersection with explicit rate origin. Evaluate the
  original strips and expanded windows at r = 21.4, 21.8 and 22.2. Predict
  the two-strip result does not extend to 58/64 recovered at 22.2.
  Freeze the joint maximum across windows, offset and reversed nulls, and
  planted trials before opening new home scores. Treat 58/64 as the minimum
  for an exclusion at measured completeness. Report an unresolved tail if
  the empirical rank cannot reach 0.001. Leave out the 166-frame night as
  a paired control. Predict shorter pixel dwell reduces noise inflation.
