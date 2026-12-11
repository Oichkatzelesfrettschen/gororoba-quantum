# Outer data uniform in kappa: stop report for the remainder bound and the far side of C*

Status: stop report for two parts of plan step even-branch-count-and-identity
([casimir-like-wormholes.json](../../state/plans/casimir-like-wormholes.json)), whose acceptance closes each part by a
retained record with predictions first or by a stop report naming its obstruction. The two parts are the outer-tail
remainder beyond first order in kappa, uniform as kappa -> 0 (item 2 of the step), and the far side of the
implicit-function neighborhood at C*, toward C = 105/32 (item 5). Both rest on a bound of the outer data of the even
equation uniform in kappa on the closed sector 0 <= arg kappa <= pi/2, and that bound stays unproved; each part also
needs further pieces of its own, listed under the obstructions. Pull request 1198 stop-reported both parts first:
[outer-tail-remainder-bound.md](outer-tail-remainder-bound.md) for item 2, whose fitted majorant the exact one below
replaces, and [finite-part-form-index.md](finite-part-form-index.md) for item 5, whose Newton-Kantorovich radius still
waits on enclosed inputs (obstruction 4).

## What is settled

- Exact majorant. abs(delta V) <= 14.3586 / rho^3 on rho >= 5 for every C in [16/5, 10], in ball arithmetic from the
  exact rational outer potential ([outer-potential-exact.md](outer-potential-exact.md)).
- Count-boundary data. The Riccati enclosure encloses u' / u of the exact decaying solution at rho_l(400) and
  rho_l(2000) on the whole boundary of the count rectangle, Re s >= 7e-4
  ([outer-tail-riccati.md](outer-tail-riccati.md)). Its anchor sits at a fixed rho_1, so its bounds hold box by box
  and stop short of kappa -> 0.
- Whittaker reduction. In the areal variable the energy term is exactly Coulomb, so without delta V the decaying
  solution is W_(k,mu)(2 kappa rho) with k = -2 kappa / 3 and mu^2 = 6 + (C - 4)^2 / 64. With delta V, u = W (1 + h)
  and h solves the Volterra equation h(rho) = int_rho^inf K(rho, t) delta V(t) (1 + h(t)) dt with
  K(rho, t) = W(t)^2 int_rho^t W(sigma)^-2 d sigma and d_rho K(rho, t) = -(W(t) / W(rho))^2
  ([whittaker-tail-comparison.md](whittaker-tail-comparison.md), [outer-tail-coulomb.md](outer-tail-coulomb.md)).
- Base point and real side of C*. C* = 3.27702239954364 +- 4.4e-13 is the only real zero of the zero-energy Wronskian
  on [16/5, 10] and a simple one, and the zero-energy limit along real lambda = s^2 >= 0 is continuous, jointly in C
  and at a rate linear in lambda ([threshold-wronskian.md](threshold-wronskian.md)).

## Obstructions

1. Uncertified bound c_1. Since K(rho, t) = W(t)^2 int_rho^t W(sigma)^-2 d sigma and d_rho K = -(W(t) / W(rho))^2,
   one constant c_1 = sup over t >= sigma >= rho_b of abs(W(t) / W(sigma))^2 on the closed sector bounds both:
   abs(K) <= c_1 (t - rho) and abs(d_rho K) <= c_1. With M = 14.3586 the Volterra operator then has norm at most
   c_1 M / (2 rho_b), uniformly down to kappa = 0; Picard iteration gives abs(h) <= exp(c_1 M / (2 rho_b)) - 1, and the
   log-derivative u' / u = W' / W + h' / (1 + h) follows from abs(h') <= c_1 M (1 + sup abs(h)) / (2 rho^2). The
   evidence for c_1 is sampled: 1.0171 at most on the refine grid (results below), so c_1 = 1.05 with rho_b = 15.1
   gives norm 1/2. Along a ray abs(W(t) / W(sigma))^2 = exp(2 int_sigma^t Re L) with L = W' / W, so a Riccati
   enclosure of L ([whittaker-tail-comparison.md](whittaker-tail-comparison.md), "Computational obstructions",
   route 5) bounds c_1; on the imaginary axis Re L changes sign where the Coulomb term makes the local wavenumber fall,
   so the bound is 1 plus a Liouville-Green excess, not 1. The kernel ratio abs(K) / min(t, 1 / abs(kappa)) of the
   earlier samples (largest 1.24709) concerns the 1 / abs(kappa) branch, which this contraction does not use.
2. Item 2 needs more than the outer bound. The remainder sits in the connection ratio B/A = [Whittaker ratio]
   (1 + epsilon(kappa)) on 5 < l < 100 ([outer-tail-remainder-bound.md](outer-tail-remainder-bound.md)). After the
   bound at rho_b, the data must be carried inward from rho_b to the match radius uniformly in kappa, a compact interval
   on which the equation depends continuously on kappa up to kappa = 0, and epsilon(kappa) must be extracted from the
   bounded solution.
3. The corner kappa -> 0 and the tail t -> infinity. A finite box cover in (abs(kappa), arg kappa, mu, rho, t) reaches
   neither. Direct ball evaluation of U fails there: a ball of width 1e-6 in z, a or b passed to acb.hypgeom_u returns
   relative radius 1.0 at abs(z) = 0.90, and a C-box of width 1e-2 does the same at abs(z) = 4.6
   ([whittaker-tail-comparison.md](whittaker-tail-comparison.md), "Computational obstructions" 2 and 3). A certificate
   therefore evaluates W and M at points only (W_(k,mu)(z) = exp(-z/2) z^(mu + 1/2) U(1/2 + mu - k, 1 + 2 mu, z) and
   M_(k,mu)(z) = exp(-z/2) z^(mu + 1/2) 1F1(1/2 + mu - k, 1 + 2 mu, z), DLMF 13.14.3 and 13.14.2) and covers parameter
   boxes through Taylor models of an ODE, as the Riccati boxes do, with an analytic piece for small abs(kappa) rho
   and for large t, where the Liouville-Green amplitude settles.
4. Item 5 needs more than the outer bound. The implicit-function theorem acts on the half-sheet continuation F+ of the
   matching bracket Q - P c_mu kappa^(2 mu) g(kappa) in lambda = s^2, which is C^2 near (0, C*) since mu > 2, under H1
   (dQ/ds^2 (0, C*) != 0) and H2 (dQ/dC (0, C*) != 0) ([threshold-expansion.md](threshold-expansion.md), "Continuation,
   on each half-sheet"). A Newton-Kantorovich radius that reaches 105/32 (C - C* = 0.0042, abs(s^2) = 1.1e-3) needs
   enclosed Q, P and their first and second derivatives there, certified H1 and H4 (a negative finite-part norm at
   C*), and a bound on the remainder of g beyond first order, which the uniform outer bound supplies. The alternative
   Hurwitz route needs an enclosed Im(s^2) != 0 on (C*, 105/32), a uniform root bound and the limit s -> 0 at C*
   ([finite-part-form-index.md](finite-part-form-index.md)). Toward 105/32 the tracked roots sit within 2e-5 of the
   imaginary axis, where the decaying solution turns outgoing and the real-side comparison of threshold-wronskian.md
   fails.

## Cost basis

- Measured. The 48-point sample took 26 s on four workers for 14,400 point evaluations of the kernel in mpmath at 40
  digits, about 7.2 ms of worker capacity per evaluation; the 384-point sample took 52.5 s for 61,440, about 3.4 ms.
  These are point evaluations; the cost of a Taylor-model box is unmeasured.
- Hypothesis. A certificate comprises Taylor-model enclosures of c_1 over parameter boxes, the analytic
  pieces for small abs(kappa) rho and large t, the inward leg and the extraction of epsilon(kappa) for item 2, and
  the inner enclosures for item 5: several hundred lines of code and a derivation of a few pages, each with its own
  predictions and review. Timing one box sets the budget.

## Finer sample near the imaginary axis (predictions committed before the run)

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
Script sha256 at that commit `077d63f0c7846beeb1c2801609237f70c7f2a2caa9b2f7c87a44692ce84574c8`. Record
[whittaker-kernel-refine.json](whittaker-kernel-refine.json), sha256
`a03d67ea406b9c8ce61978ae6988a38fb1c415b05ec765a852293941a2aeb79d`. Commit `1f204101e` gives the script its own
import path for parallel.py (sha256 `16fe13636d9859956c63583d98f0bb01862678f8915f7b661c616c50f566cd40`); its rerun
writes the same record byte for byte.

| Id | Result | Verdict |
|---|---|---|
| K1 | largest ratio 1.24689, at C = 10, abs(kappa) = 1e-3, arg kappa = pi/2, rho = 20; the 48-point maximum 1.2466885865285606 reappears exactly in the rho = 36 row (the committed lower end 1.2467 rounds it up by 1.1e-5) | pass |
| K2 | 1.24689 on the imaginary axis against 0.651 at arg kappa = 3 pi/8 | pass |
| K3 | at C = 4 on the imaginary axis, the maxima over rho in {5, 20, 36, 400} are 1.23602, 1.23587 and 1.23433 at abs(kappa) = 1e-4, 1e-3 and 1e-2; the single row rho = 400, abs(kappa) = 1e-2 (abs(kappa) rho = 4) reads 1.09224 | pass, as a maximum over rho |

Reading. The eightfold finer t grid raises the maximum by 0.02 percent, so the sample's 7 percent margin under 4/3
survives this test. The pass covers the sampled points only.

Lead (hypothesis, from whittaker-kernel-refine.json). On the imaginary axis at C = 10 and abs(kappa) <= 1e-2, eleven of
the twelve rows have their maximum at abs(kappa) t in [3.7947, 3.8729] with ratio in [1.24539, 1.24690], for rho from 5
to 400; the twelfth, rho = 400 at abs(kappa) = 1e-2 (abs(kappa) rho = 4), reads 1.10175 at abs(kappa) t = 5.78. So for
small y = abs(kappa) rho the ratio behaves as a function of x = abs(kappa) t alone. On the imaginary axis the sampled
maximum grows with mu (1.236 at mu = sqrt(6), 1.247 at mu = 2.562); at arg kappa = 3 pi/8 it falls slightly with mu.
Falsifier, committed in `99c42238e`: the k = 0 kernel evaluated directly with a supremum more than 1e-3 from 1.2469 at
C = 10, or outside x in [3.7, 4.0].

## Check of the lead: the k = 0 kernel (run from `1f204101e`)

[whittaker_kernel_limit.py](whittaker_kernel_limit.py) sets k = 0, abs(kappa) = 1e-8 and rho = 5 (y = 5e-8) and
evaluates the same kernel on 4000 geometric points of x in [1e-2, 50], for C in {4, 10} and five angles. Run on the
same host: 21.1 s wall, 33 MB peak, exit 0. Script sha256
`f700c410b1f74798c0eb552903e211dc96527d9c1241591e77f195acf3e7b619`; record
[whittaker-kernel-limit.json](whittaker-kernel-limit.json), sha256
`346aa8f431ae76947ee402c0532664a98d17b516f9cf39eb195db58b2c9ceadb`.

- Imaginary axis: supremum 1.24709 at x = 3.8265 for C = 10 and 1.23605 at x = 3.7062 for C = 4. The C = 10 value lies
  2.2e-4 from 1.2469 and inside [3.7, 4.0], so the lead survives its falsifier. The finer sample's 1.24689 sits 2.0e-4
  below the limit value, a gap consistent with the 2 percent spacing of its t grid and with its finite kappa and k;
  the two samples do not separate those causes.
- Closed form: on the imaginary axis for x >= 1 the ratio equals x abs(I_mu(i x) K_mu(i x)), a reviewer's reduction
  through DLMF 13.18.8 and 13.18.9, to within 5.1e-37 at every grid point.
- Other angles: the maximum is 0.6193 (C = 4) and 0.6185 (C = 10) at arg kappa = 3 pi/8, and below 0.5 at arg kappa
  in {0, pi/8, pi/4}, where the ratio rises toward 1/2 at the end of the x range.

Reading. For y -> 0 the bound reduces to the one-variable functions x abs(I_mu(i x) K_mu(i x)) on the imaginary axis
and their counterparts at the other angles, which ball arithmetic can enclose for each mu. The regime y >= y_0 > 0
with kappa -> 0 stays a two-variable domain in (y, x) with a large-x tail, and uniformity over the angle needs its own
argument; the sample takes five angles.

## Derivative-kernel bound c_1 (predictions committed before the run)

From K(rho, t) = W(t)^2 int_rho^t W(sigma)^-2 d sigma, abs(K(rho, t)) <= c_1 (t - rho) with c_1 = sup over
t >= sigma >= rho_b of abs(W(t) / W(sigma))^2, and d_rho K = -(W(t) / W(rho))^2 gives abs(d_rho K) <= c_1. With
abs(delta V) <= M / t^3 the Volterra norm is then at most c_1 M int_rho^inf (t - rho) t^-3 dt = c_1 M / (2 rho_b), and
abs(h') <= c_1 M (1 + sup abs(h)) / (2 rho^2). One constant therefore carries both the contraction and the
log-derivative, and the min(t, 1 / abs(kappa)) form of obstruction 1 is sharper than the contraction needs.

Mechanism of the prediction. On the imaginary axis the local wavenumber obeys p^2 = abs(kappa)^2 (1 + 4 / (3 rho))
- (mu^2 - 1/4) / rho^2, from u'' = (kappa^2 (1 + 4 / (3 rho)) + (mu^2 - 1/4) / rho^2) u with k = -2 kappa / 3. The
Liouville-Green amplitude squared goes as 1 / p, and p^2 falls with rho beyond rho = 1.5 (mu^2 - 1/4) / abs(kappa)^2,
so abs(W)^2 rises there by at most sqrt(p_max^2 / abs(kappa)^2), about 1.02 at abs(kappa) = 0.75. Below that radius
abs(W)^2 falls, as x (J_mu(x)^2 + Y_mu(x)^2) does at k = 0. Off the axis the factor exp(-2 Re(kappa) (t - sigma))
pulls the ratio down.

Run: whittaker_derivative_bound.py on the 160 rows of the refine grid, script in the commit of these predictions. A
smoke test of two rows on the authoring machine, after D1 to D3 were written and before this commit, read c_1 = 1.0159
at abs(kappa) = 0.75, arg kappa = pi/2, C = 10, rho = 20, and 1.0 at abs(kappa) = 1e-3, rho = 5; the predictions
keep their text.

| Id | Prediction | Counts against it |
|---|---|---|
| D1 | the largest sampled c_1 lies in [1, 1.05], at abs(kappa) = 0.75 on the imaginary axis | a value above 1.05, or the maximum at another modulus or angle |
| D2 | every row with abs(kappa) <= 1e-2 has c_1 <= 1.001 | a row above 1.001 |
| D3 | every row at arg kappa = 3 pi/8 has c_1 <= 1.001 | a row above 1.001 |

## Results of the c_1 sample (run from `3d0bcdf6c`)

Run on the same host: 41.2 s wall, 34 MB peak, exit 0. Script sha256
`d6078e53a06405b2a3ebee2a2fe95d771238f6c94e43e7deea484283091b4183`; record
[whittaker-derivative-bound.json](whittaker-derivative-bound.json), sha256
`54180a51bb700ee3c95246abec0911c172d5b0d8480e4be3651e725e7917ebcb`.

| Id | Result | Verdict |
|---|---|---|
| D1 | largest c_1 1.01710, at abs(kappa) = 0.75, arg kappa = pi/2, C = 4, rho = 20; the four stiffness values at that point give 1.0159 to 1.0171 | pass |
| D2 | every row with abs(kappa) <= 1e-2 reads c_1 = 1 exactly: abs(W)^2 falls monotonically over the sampled t | pass |
| D3 | every row at arg kappa = 3 pi/8 reads c_1 = 1 exactly | pass |

Reading. The largest values sit at sigma = rho and at the last grid point t = 10 rho. The leading Liouville-Green
estimate of the limit t -> infinity, sqrt(p(rho)^2 / abs(kappa)^2), is 1.0203 at abs(kappa) = 0.75, rho = 20, C = 4,
and 1.0191 at C = 10 (mu^2 - 1/4 = 5.75 and 6.3125). Since abs(W_(k,mu)(z)) -> abs(z^k) on the imaginary axis (DLMF
13.14.21), the limit itself is exp(2 pi abs(kappa) / 3) / abs(W(2 i abs(kappa) rho))^2. A point check in mpmath at 50
digits (exploratory, run after the review of the correction) gives 1.020358 at C = 4 and 1.019140 at C = 10, and the
ratio at C = 4 reads 1.019684 at t = 1000 and 1.020223 at t = 5000, so the supremum over all t exceeds the sample
there. At abs(kappa) <= 1e-2 the sampled t stops at 50 / abs(kappa), short of the radius 1.5 (mu^2 - 1/4) /
abs(kappa)^2 where the amplitude starts to rise, so D2 covers the falling part alone; the leading estimate puts the
rise beyond at the same Liouville-Green factor, which tends to 1 with abs(kappa), and a remainder bound is open. The pass covers the sampled
points only.

## Next discriminating steps

- Enclose c_1 on the sector: a Riccati enclosure of Re L for abs(kappa) rho bounded below, and for small
  abs(kappa) rho the k = 0 amplitude x (J_mu(x)^2 + Y_mu(x)^2) with its perturbation in k, with the prediction
  c_1 <= 1.05 on rho >= 15.
- Carry the outer data inward from rho_b to the match radius and extract epsilon(kappa) for item 2.
- Time one Taylor-model box of the Riccati route for L = W' / W at small abs(kappa) rho before setting a budget.
