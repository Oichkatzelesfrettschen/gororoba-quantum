# Inward transfer and the limits of the connection coordinates

## Predictions for the retained inputs

An exploratory expansion of the rational potential suggests a global majorant
with its sharp coefficient at infinity. The check uses the recorded rational
expression rather than fitting values at large radius. The comparison
amplitude bound enters as an explicit analytic hypothesis.

| Input | Prediction | Falsifier |
|---|---|---|
| [Exact potential](outer-potential-exact.json) | On the full stiffness range, $0<-x^3\\delta V<1033/72$ for $x>0$. | Failure of the coefficient signs after clearing the denominator, or a strictly smaller constant passing at $C=10$ in the limit. |
| Majorized Picard series | The correction disk excludes $-1$ from radius 10 onward. At 5 the same disk contains it. | A series bound at 10 at least one, or a first term at 5 at most one. |
| [Coulomb connection](outer-tail-coulomb.md) at $C=10$ | A simple zero of the comparison ratio occurs on the positive real axis below 0.1. | A gamma cancellation or a zero outside this range. |
| [Continuation](continuation.json) and [neutral enclosure](threshold-wronskian.json) | The quoted scales 0.0042 and 0.0011 are too small as literal radii for the retained endpoint. The endpoint lies left of the count rectangle. | The exact stiffness displacement fits 0.0042, the stored squared root fits 0.0011, or its principal square root has real part at least 0.0007. |

The last row tests stored binary64 data and bracket endpoints. It cannot
certify a root of the differential equation.
