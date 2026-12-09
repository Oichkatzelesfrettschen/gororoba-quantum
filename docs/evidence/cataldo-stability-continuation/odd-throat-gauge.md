# Odd radial modes with X'(0) != 0: gauge at the throat

Status: exact symbolic constraint ([throat-structure.json](throat-structure.json), producer
[throat_structure.py](throat_structure.py)) and a gauge derivation by hand. Item 3 of the successor row asked for odd
perturbations with X'(0) != 0 in a gauge other than the comoving one; the derivation shows that such a perturbation is
the image of a regular comoving one with X'(0) = 0, so the comoving odd sector misses no regular mode.

## The comoving constraint (exact)

For a mode exp(s t) in the diagonal metric (nu = n0 + n, lambda = m0 + mm, areal radius r0 + X), the linearized
G^t_y is 2 s exp(-2 n0) (X' - n0' X - mm r0') / r0. In the comoving gauge the fluid is at rest and the background
stress is diagonal, so T^t_y = 0 at linear order, and

mm = (X' - n0' X) / r0'.

On the omega = 3 background r0' = 2 y and n0'(0) = 0, so X = a + b y + c y^2 gives mm = b/(2 y) - a/4 + c - b y/4.
A comoving perturbation with a regular metric therefore has X'(0) = 0.

## The gauge freedom at the throat

A coordinate change y -> y + xi(y) exp(s t) shifts the radial velocity as delta u^y -> delta u^y + s u^t xi and the
areal radius as X -> X - r0' xi = X - 2 y xi, so X'(0) shifts by -2 xi(0): the value of X'(0) is the coordinate
displacement of the throat, which the gauge fixes. xi = -delta u^y / (s u^t) reaches the comoving gauge. The time
displacement T(y) exp(s t) that then restores g_ty = 0 solves T' = exp(2 (m0 - n0)) s xi plus a regular multiple of the
off-diagonal perturbation, a first-order equation with coefficients smooth at the throat (u^t = exp(-n0) > 0). Both
displacements are regular when the metric and velocity perturbations are regular and s != 0. A regular odd perturbation with X'(0) != 0 in another gauge is therefore the
image of a regular comoving one, where X'(0) = 0 holds by the constraint.

Physical reading: to linear order in a growing mode, the throat stays on the fluid element at y = 0.

Reach: s != 0, u^t != 0 and a regular radial velocity; the matter carries no radial momentum beyond delta u^y. The odd
sector itself is checked at C = 10 only (the reconciliation note); a count of odd modes at other C is outside item 3.
