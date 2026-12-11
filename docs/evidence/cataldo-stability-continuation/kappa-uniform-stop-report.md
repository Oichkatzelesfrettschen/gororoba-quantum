# Outer data uniform in kappa: stop report for the remainder bound and the far side of C*

Status: stop report for two parts of the successor row that wait on one missing bound. Item 2's remaining part is a
bound on the outer-tail remainder uniform in kappa as kappa -> 0. Item 5's remaining part is the far side of the
implicit-function neighborhood at C*, toward C = 105/32. Both need outer data of the even equation bounded uniformly in
kappa on the closed sector 0 <= arg kappa <= pi/2, and that bound is not proved. The pieces below are settled; the
obstruction, its cost and the next discriminating step follow.

## What is settled

- Exact majorant. abs(delta V) <= 14.3586 / rho^3 on rho >= 5 for every C in [16/5, 10], in ball arithmetic from the
  exact rational outer potential ([outer-potential-exact.md](outer-potential-exact.md)).
- Count-boundary data. The Riccati enclosure encloses u' / u of the exact decaying solution at rho_l(400) and
  rho_l(2000) on the whole boundary of the count rectangle, Re s >= 7e-4
  ([outer-tail-riccati.md](outer-tail-riccati.md)). Its anchor sits at a fixed rho_1, so its bounds hold box by box
  and do not extend to kappa -> 0.
- Whittaker reduction. In the areal variable the energy term is exactly Coulomb, so without delta V the decaying
  solution is W_(k,mu)(2 kappa rho) with k = -2 kappa / 3 and mu^2 = 6 + (C - 4)^2 / 64, and with delta V it solves a
  Volterra equation with kernel K(rho, t) built from W and M_(k,mu) ([outer-tail-coulomb.md](outer-tail-coulomb.md),
  [whittaker_kernel_explore.py](whittaker_kernel_explore.py)).
- Base point and real side of C*. C* = 3.27702239954364 +- 4.4e-13 is the only real zero of the zero-energy Wronskian
  on [16/5, 10] and a simple one, and the zero-energy limit along real lambda = s^2 >= 0 is continuous, jointly in C
  and at a rate linear in lambda ([threshold-wronskian.md](threshold-wronskian.md)).

## Obstruction

1. No certified kernel bound. The contraction of the Volterra series needs abs(K(rho, t)) <= c min(t, 1 / abs(kappa))
   for t >= rho >= rho_b on the closed sector. Then the series contracts by c 14.3586 / rho_b uniformly down to
   kappa = 0. The only evidence is a sample at 40 digits: largest ratio 1.2467, at C = 10, abs(kappa) = 1e-3 on the
   imaginary axis ([whittaker-kernel-explore.json](whittaker-kernel-explore.json)). The sample clears the conjectured
   c = 4/3 by 7 percent, and its maximum moves with the t grid.
2. The log-derivative. The count and the implicit-function argument use u' / u, which needs the same bound for the
   rho-derivative of K. The sample leaves that derivative out.
3. The corner kappa -> 0 and the tail t -> infinity. A finite box cover in (abs(kappa), arg kappa, mu, rho, t)
   reaches neither kappa = 0 nor t = infinity. A certificate needs an analytic piece there: the uniform asymptotics of
   W_(k,mu) and M_(k,mu) for small k, or a comparison with the zero-energy kernel built from rho^(1/2 +- mu).
4. Item 5 needs more than the bound. Toward C = 105/32 the tracked roots sit within 2e-5 of the imaginary axis, where
   the decaying solution turns outgoing and the real-side comparison argument fails. The threshold expansion
   ([threshold-expansion.md](threshold-expansion.md)) predicts a term kappa^(2 mu) that is not analytic in lambda, so the
   implicit function is a function of kappa on the closed sector, and branch identity across (C*, 105/32) follows only
   from continuity in kappa there. The uniform bound supplies that continuity. Without it, the neighborhood stops at
   the base point and the real side.

## Cost and mechanism of a certificate

- Ball arithmetic is available. python-flint 0.9.0 offers acb.hypgeom_u and acb.hypgeom_1f1, which give ball
  enclosures of W_(k,mu)(z) = exp(-z/2) z^(mu + 1/2) U(1/2 + mu - k, 1 + 2 mu, z) and of M_(k,mu) through 1F1. A box
  enclosure of K over a parameter box then follows in the way of the Riccati boxes.
- Measured basis (hypothesis for the cost). The exploratory sample took 26 s on four workers for 14,400 kernel
  evaluations at 40 digits, about 7 ms of one core per evaluation. The number of boxes that a cover of the
  five-parameter domain needs is unknown. Profile one box first, then set the budget.
- Size of the work (hypothesis). A box enclosure of K and its rho-derivative, an analytic corner piece and its
  junction with the boxes, and the contraction argument written out: a script of several hundred lines and a
  derivation of a few pages, each with its own predictions and review.

## Next discriminating step: a finer sample near the imaginary axis (predictions committed before the run)

The sample's maximum sits on the imaginary axis and moves with the t grid, so the cheapest test of the conjecture is a
finer t grid there. [whittaker_kernel_refine.py](whittaker_kernel_refine.py) takes the same ratio at 384 points of t
per row in place of 48, on arg kappa in {3 pi/8, pi/2}, for the five moduli 1e-4 to 0.75, C in {16/5, 3.2770224, 4,
10} and rho in {5, 20, 36, 400}: 160 items through parallel.py at 40 digits, run on an aarch64 cloud host with four
workers (61,440 evaluations against 14,400, so about 2 minutes predicted). Every 48-point sample of the original
imaginary-axis rows is one of its points, since 384 = 8 x 48 on the same geometric t grid.

| Id | Prediction | Falsifier |
|---|---|---|
| K1 | the largest ratio over the 160 items lies in [1.2467, 4/3] | a ratio above 4/3 (refutes the conjecture as stated), or one below 1.2467 (the run fails to reproduce the 48-point maximum its grid contains) |
| K2 | the maximum sits on the imaginary axis (arg kappa = pi/2) | a larger value at arg kappa = 3 pi/8 |
| K3 | at C = 4, where mu reaches its least value sqrt(6), the imaginary-axis maximum stays within 2 percent of 1.236 for abs(kappa) <= 1e-2 | a value outside [1.211, 1.261] there |

K1 is the decisive line: a value above 4/3 withdraws the conjecture, and the bound then needs a larger c, with
rho_b = 2 c 14.3586 for a contraction of one half. A pass leaves the conjecture a sampled statement; it proves nothing
between the grid points.

## Results of the finer sample (run from `255b1f6c6`)

Run on an aarch64 cloud host (python 3.14.4, mpmath at 40 digits, four workers): 52.5 s wall, 33 MB peak, exit 0.
Script sha256 `077d63f0c7846beeb1c2801609237f70c7f2a2caa9b2f7c87a44692ce84574c8`. Record
[whittaker-kernel-refine.json](whittaker-kernel-refine.json), sha256
`a03d67ea406b9c8ce61978ae6988a38fb1c415b05ec765a852293941a2aeb79d`.

| Id | Result | Verdict |
|---|---|---|
| K1 | largest ratio 1.24689, at C = 10, abs(kappa) = 1e-3, arg kappa = pi/2, rho = 20; the 48-point maximum 1.24669 reappears exactly at rho = 36 | pass |
| K2 | 1.24689 on the imaginary axis against 0.651 at arg kappa = 3 pi/8 | pass |
| K3 | at C = 4 on the imaginary axis, 1.23602, 1.23587 and 1.23433 at abs(kappa) = 1e-4, 1e-3 and 1e-2 | pass |

Reading. The eightfold finer t grid raises the maximum by 0.02 percent, so the sample's 7 percent margin under 4/3
survives this test. The conjecture c <= 4/3 remains a sampled statement.

Lead (hypothesis, from this record). On the imaginary axis at C = 10 and abs(kappa) <= 1e-2, every row's maximum sits
at abs(kappa) t between 3.79 and 3.87 and lies between 1.2454 and 1.2469, for every rho from 5 to 400 (the rows at
rho = 400 and abs(kappa) = 1e-2, where abs(kappa) rho = 4, fall lower). The ratio therefore behaves as a function of
x = abs(kappa) t alone as kappa -> 0 with abs(kappa) rho small, and it grows with mu (1.236 at mu = sqrt(6), 1.247 at
mu = 2.562). If so, the corner kappa -> 0 of obstruction 3 reduces to the supremum over x of one explicit kernel
built from the k = 0 Whittaker functions, which are Bessel functions of order mu at imaginary argument. That is a
one-variable problem for each mu that ball arithmetic can enclose. Falsifier: the same sample at abs(kappa) = 1e-6
and 1e-8, or the k = 0 kernel evaluated directly, giving a supremum that differs from 1.2469 by more than 1e-3 at
C = 10, or one that sits outside x in [3.7, 4.0]. The boxes then need to cover only abs(kappa) rho bounded away from
zero, and the matching between the two regimes is the remaining piece of the certificate.
