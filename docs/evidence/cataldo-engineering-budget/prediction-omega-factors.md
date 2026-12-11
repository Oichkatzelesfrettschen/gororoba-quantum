# Proper-volume and affine factors at general omega: prediction

Written 2026-12-11T07:38Z, before any quadrature of `F(omega)` or `A(omega)` away from omega = 3 runs and before the
stability search of P6 runs in this work. It succeeds [prediction.md](prediction.md), whose bytes stay as committed.
The closed forms below stand in item E4 of the
[engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md) since commit 09ac7beef as inferences
from hand algebra; the merged record certifies them at omega = 3 alone.

Definitions, with `u = r0/r` and the shape function `b` of Cataldo eq. (40), for which
`1 - b/r = (1 - u)(1 + u/omega)`:

- `F(omega)` is the integral of `du / sqrt((1 - u)(1 + u/omega))` over 0 < u < 1, the ratio of the proper-volume to
  the coordinate-volume integral of `rho + p_r`.
- `A(omega)` is the integral of `sqrt(1 - u) (1 + u/omega)^(omega/2) du` over 0 < u < 1, with the two-sided affine
  integral along a radial null ray equal to `-A(omega) c^4 / (2 pi G r0)`.

Sample set: omega = -2, -3/2, 1/2, 1, 2, 3 and 5. The first two lie on the branch omega < -1; on 0 < omega < 1 the
integrals run over the continuation past `r_max`, as the ledger's coordinate integral does.

## P1. Closed form of F

- Prediction: a ball quadrature at 256 bits of `2 dt / sqrt(1 + (1 - t^2)/omega)` over 0 < t < 1 lies within 1e-60 of
  `2 sqrt(omega) asin(1/sqrt(1 + omega))` at omega = 1/2, 1, 2, 3 and 5, and within 1e-60 of
  `2 sqrt(-omega) asinh(1/sqrt(-omega - 1))` at omega = -2 and -3/2. Each form is the difference of an antiderivative
  whose derivative identity holds for symbolic omega. `F(1) = pi/2`.
- Against it: a sample whose enclosures differ by 1e-60 or more, or a derivative identity that leaves a remainder.

## P2. Closed form of A

- Prediction: a ball quadrature of `2 t^2 (1 + (1 - t^2)/omega)^(omega/2) dt` over 0 < t < 1 lies within 1e-60 of
  `(2/3) 2F1(-omega/2, 1; 5/2; -1/omega)` at the seven samples. `A(2) = 4/5` and `A(-2) = 4 - pi` exactly, each from
  an antiderivative, and `A(3) = 4 pi/(9 sqrt(3))` as the merged record holds. At omega = -1 the integrand is 1.
- Against it: a sample whose enclosures differ by 1e-60 or more, or an exact value outside its enclosure.

## P3. Tie of A to the source metric

- Inputs: the lapse of Cataldo eq. (41), `e^{2 phi} = (omega r/(omega r + r0))^(omega - 1)`, and
  `kappa (rho + p_r) r0^2 = -((1 + omega)/omega) u^4` from the retained stress components.
- Prediction: the two-sided integral of `e^{-phi} (rho + p_r) dr / sqrt(1 - b/r)` equals
  `-(2 (1 + omega)/(omega kappa r0)) J(omega)`, with `J` the integral of
  `u^2 (1 + u/omega)^(omega/2 - 1) / sqrt(1 - u)` over 0 < u < 1, and `A = ((1 + omega)/(2 omega)) J` by one
  integration by parts: the derivative of `u sqrt(1 - u) (1 + u/omega)^(omega/2)` leaves the polynomial identity
  `(1 - u)(1 + u/omega) - (1 + u/omega - u - ((3 + omega)/(2 omega)) u^2) = ((1 + omega)/(2 omega)) u^2`, and the
  boundary terms vanish. Ball quadratures of both sides agree within 1e-60 at the seven samples.
- Against it: a remainder in the polynomial identity, or a sample where the two quadratures differ by 1e-60 or more.

## P4. Proper-volume product

- Prediction: `(F (1 + omega)/omega)^2 / 8` exceeds 1/2 at each positive sample, as the note's bound
  `F (1 + omega)/omega > 2` requires.
- Against it: a positive sample at or below 1/2.

## P5. Record and control

- Prediction: every leaf of the committed `budget.json` (sha256
  a8841b959db9338a087c53bdc2aa85ac09ff931f06719525c49005eea788f3db) keeps its value, and the change adds keys under
  `general_omega` alone. A mutant integrand with the exponent fixed at 3/2 passes the omega = 3 check and is rejected
  by the requirement that names the affine factor at another sample.
- Against it: a moved leaf, a key added elsewhere, or a mutant accepted or rejected by another requirement.

## P6. Growth multipliers (replay)

- Inputs: `scripts/cataldo_wormhole_stability.py` at main 276b810c4 under Python 3.14.7 with every repository pin, on
  x86-64 (Zen 4). The table of the
  [reconciliation note](../../notes/topics/casimir-wormhole-zpe-reconciliation.md) is the baseline.
- Prediction: the growth times `1/sqrt(s^2)` of the four search rows with a growing mode round to the table's
  0.6712 (omega = 3, slope), 1.0731 (3, isotropic), 0.8460 (1, slope) and 0.9809 (1, isotropic) at the digits
  printed, and the `shooting` section of the run agrees with the retained `shooting.json` in every isotropic
  `re_s` to five significant digits.
- Against it: any of the four times off its printed digits. The run retains no record; a deviation is reported as
  found and the constant in the budget script stays.
