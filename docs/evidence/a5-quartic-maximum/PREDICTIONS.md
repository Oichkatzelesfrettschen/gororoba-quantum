# Predictions for the quartic Gram maximum in dimension 32

On the unit sphere of the real Cayley–Dickson algebra of dimension 32, set
(M_a=L_a^T L_a) and (F(a)=\operatorname{tr}(M_a^2)). The top-dimensional
zero divisor (a=(e_1-e_{10}+e_{18}+e_{25})/2) has predicted value 88.
One exact normalized value above 88 refutes global maximality.

1. Start from each of the 256 retained dimension-32 Cayley–Dickson sphere
   samples of the Gram spectrum study. Reproduce its original vectors in
   their original order and match their initial mean second moment against
   the retained record. For a second family, take the four octonion blocks
   of each vector, project each to its imaginary part, orthonormalize the
   four blocks in their given order, and scale each to norm 1/2. Their
   four-by-four Gram matrix must equal the identity divided by four.
2. Maximize the scale-invariant quotient (F(x)/|x|^4) from both
   families. Predict an endpoint of at least (88-10^{-7}) in each
   family and zero endpoints above (88+10^{-7}). Evaluate the final
   vectors again with the dense Gram matrix. An endpoint exceeding the
   tolerance triggers an exact rational check of its direction. Report
   any solver failure or nonstationary endpoint.
3. Check the objective's derivative by a central finite difference at an
   initial vector. The relative disagreement must be below (10^{-6}).
   The unit basis gives 32. The named four-term witness gives 88 by exact
   integer arithmetic. The corresponding sedenion witness
   ((e_1-e_{10})/\sqrt2) gives 24. Removing the Cayley–Dickson signs
   makes the normalized equal-coordinate vector attain 1024 in dimension 32.
4. At the named witness, the differential on the sphere vanishes and the
   tangent Hessian is negative semidefinite. One positive eigenvalue
   refutes even local maximality. A flat tangent direction by itself
   leaves higher derivatives unresolved.

A finite search can refute the bound. Passing endpoints alone cannot prove
it. The retained sphere input identifies the prior random draws and requires
no new randomness.
