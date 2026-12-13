# Wigner exponent review

The T3 packet at 5c55c70015b6ca89d16fb25c3ca0f97ee1c19729 contains the
derivation, the Python recurrence and the SMT query. The brief treats the
simple neutral crossing, normalized slopes, singular coefficient and upper
Newton disk as inputs. It asks for falsifiers of the analytic continuation,
convergence, coefficient and transfer to the physical width.

## Findings

The in-session review checks the logarithmic Wronskian and the
normalization at the throat. Both columns have the same change of
dependent variable. The normalized slope and the determinant at neutrality
give a positive leading width. The mixed coefficient supplies a direct
control on the proposed cancellation.

Neon high reaches its six-minute limit without a report.
OpenCode Go Muse Ember 1.1 Free checks the signs, the opposite exponents
and the running-power convention. It asks for explicit disks, pole
avoidance, the outgoing branch, a direct sign proof, the Whittaker source,
and checks of the nonzero cubic coefficient and quoted interval widths.

The revision at 95fb494d1 specifies the closed complementary subspaces,
complex gap, exterior pole radius, principal logarithm, connected half
disk and uniform kernel bound on compact subsets. The Wronskian gives
the sign without assuming it from the upper branch. DLMF 13.14.33
supplies the two connection factors. The note states both the arbitrary
shift and the specialized quartic. The gate binds the neutral bracket
by digest, proves the cube is negative and checks both decimal bounds.
The rational reduction supplies the energy coefficient. The interval
test takes the neutral enclosure as input.

Sonnet 5.5 high supplies the independent fallback read. It identifies
a missing control for a quadratic energy perturbation and proposes a
translated inverse square. The check at c0044fe3b uses exact rational
constants in the energy polynomial and rejects a constant addition to
the scaled energy. A shifted pole with constant energy is exactly Bessel.
The competing numerator fails that check. With a Coulomb term the shifted
energy also carries higher powers, so the exact Bessel control sets a to
zero. The throat denominator and exponents establish regular continuation
on the positive axis. The complex argument uses real scaled radius and
complex frequency, then the identity theorem. The local expansion supplies
no numerical crossover frequency.

## Calibration

The original gate passes in 150.3 seconds and the revised gate passes
in 43.2 seconds in the pinned CPU image. These are separate replays under
different loads. The elapsed times support no performance comparison.
The original Python check rejects omission of the mixed term, a unit
change to the quartic numerator and reversal of the bracket endpoints.
The SMT query changes from unsatisfiable to satisfiable when the squared
cube numerator changes from three to four. The analytic continuation
and the asymptotic remainder remain analytic arguments.

Run `sh ci/pr_checks.sh gates --gates core-cataldo-impedance` in the
pinned runner and `z3 wigner-exponent.smt2` in the
[evidence directory](../../../evidence/cataldo-stability-continuation/wigner-exponent.md).
