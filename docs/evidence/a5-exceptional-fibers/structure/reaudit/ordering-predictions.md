# Standard basis and weight controls

For the retained input at p = 32009 and r = 10754, predict that sorted
interred and unbounded std with redSB agree at each N from 9 to 13.
A different byte sequence refutes this. Compare bounded and unbounded
slimgb wall times at each N with redSB on and off, reversing order in
the second pair. Predict a shorter bounded time in both orders with
redSB. One reversal refutes consistent speedup at that N. Use a fresh
Singular process per call and count startup. Keep the N = 6 bound 1
negative control with redSB off.

For X- and E8-bar into N-, predict that the displayed generators in
the retained coordinates cannot all be homogeneous for strictly positive
weights. Test for two nonzero monomials of one polynomial with one
strictly dividing the other. A positive grading would contradict that
witness. This test cannot exclude another coordinate system.

Use Singular -q --no-rc to omit the banner and user startup. Run timing
pairs serially to avoid interference between the two calls. Cap each
call at 180 seconds. Use the host memory limit without an address-space
cap. Timeout, missing output or a solver diagnostic invalidates the
case. Record the wall times separately from the exact basis check.
Use two workers for independent finite checks and one BLAS thread.
