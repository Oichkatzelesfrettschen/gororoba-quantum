# Finite-part comparison and the even spectral problem

## Predictions for the coefficient check

The inputs are the [rational potential](outer-potential-exact.json) and the corrected
[zero-energy record](threshold-wronskian.json). An exploratory polynomial expansion
suggests the following comparison. The independent check works with the recorded
rational expression, the spectral weight and the exact bracket. It does not solve a
discretized eigenvalue problem.

| Prediction | Falsifier |
|---|---|
| For $16/5\le C\le10$, the trial function $t=x^{-1/4}/(1+x)$ has $t''/t<V$ on $x>0$. | A coefficient of the cleared difference fails its positive lower bound. The sign at $C=0$ must fail near zero as a control. |
| On the same range $\partial_C V<1/(16x)$. | A nonpositive coefficient after clearing denominators and removing $x^2$, or the same strict coefficient test passing at $C=11$. |
| The finite part of the trial norm is $-\pi/2$ with weight $A=(3x+4)/(9x)$. The upper bound for its stiffness integral is $-3\pi/32$. | An exact primitive with a different subtraction or constant term. |
| The recorded opposite signs and exact bracket place the unique crossing below $105/32$. | A failed sign check, a bracket outside the stiffness interval or a right endpoint at or above $105/32$. |

The operator argument must also exclude spurious eigenvectors in the completion,
prove surjectivity for a conjugate pair of resolvent points and distinguish the
whole open right half-plane from a truncated count rectangle. A failed step
leaves that conclusion open even when every coefficient check passes.
