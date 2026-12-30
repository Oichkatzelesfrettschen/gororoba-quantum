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

