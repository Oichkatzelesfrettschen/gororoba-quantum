# Finite Casimir plates with silicon backing

The zero-temperature stack extends the dispersions and integration panels of
`scripts/cataldo_plate_realism.py`. The two mirrors each have vacuum behind
a silicon substrate and a film facing the gap. For K equal to the vacuum
decay constant times the gap d, s equal to imaginary frequency times d/(cK),
and q² = 1 + (ε−1)s², the TE and TM admittances are q and q/ε.
A layer with admittance Y, thickness h and load L presents
Y(L + Y tanh(Kqh/d))/(Y + L tanh(Kqh/d)). The rear load starts at one.
Positive admittances avoid cancellation when a metal film vanishes.

The normal pressure magnitude integrates K³ y/(1−y) with
y = reflection² exp(−2K). Differentiating at fixed dimensional frequency
and wave vector adds a factor 2K/[d(1−y)] to obtain the attractive
gradient. At a balanced operating point a passive single closure mode
with positive mass and damping needs stiffness per area above that
gradient. This test says little about bending, contact or fracture.

## Computed comparisons

Run `python3 scripts/cataldo_film_response.py` with the pinned CI packages.
The table shows one bracketed equality in nm per objective over 5 to 300 nm.
The film compares Drude gold with silicon. The illustrative densities
are 19300 and 2330 kg/m³. Both plates contribute to mass. The table
assumes zero frame mass and scalable area for the mass comparisons.

| Film nm | Si backing nm | Pressure | Binding per area | Normal force per mass | Binding per mass |
|---:|---:|---:|---:|---:|---:|
| 10 | 0 | 14.30 | 8.73 | 215.61 | 157.55 |
| 10 | 100 | 20.18 | 12.74 | 148.02 | 101.53 |
| 100 | 100 | 19.84 | 12.16 | unbracketed | unbracketed |
| 100 | 10000 | 19.85 | 12.17 | 27.79 | 17.49 |

At 100 nm gap with 10 nm films and 100 nm backing the gold and silicon
pressures are 4.969 and 3.429 Pa. The respective gradients are
1.761 and 1.325 × 10⁸ Pa/m. Gold gives more pressure and demands more
restoring stiffness. The respective pair masses are 0.852 and 0.5126 g/m².
The half-space energy advantage of silicon per active mass shrinks to
about 1.006 times with this backing. Adding the same frame mass per area
further favors gold. Binding denotes the magnitude of negative interaction
energy. The internal plate force supplies no net thrust.

## Audit and scope

The tests check thick mirrors against the retained half-space factors,
zero film, matched media, the two differentiated observables and the
10 nm film with 100 nm backing at two quadrature orders. Equal endpoint
signs leave interior roots undecided. Root precision reflects numerical
agreement within the model. The local Drude model omits interband response.
Real films need spectral data, temperature, roughness, nonlocal effects,
surface contamination, thickness-dependent transport and elastic mode tests.
The static 50 m radial target exceeds even the ideal 100 nm pressure by
about 1.48 × 10³⁸. The optical calculation supplies no gravitational
amplification, state-dependent quantum inequality or conserved assembly tensor.

The next comparison uses measured complex response on a characterized
substrate and checks a predicted pressure gradient against a calibrated
closure mode. A graphene or hBN sheet needs a sheet boundary law.
The bulk layer model makes no prediction for perforated sheets, tunable
correlations, superconducting transitions or nonreciprocal media.

## Frame crossover and interpretation

For a common combined frame mass per area H, define Q as the gold to
silicon ratio of binding per area or pressure. With bare stack masses
per area A and S, equal specific response occurs at H = (A−QS)/(Q−1)
when Q > 1 and A > QS. At the 100 nm gap with 10 nm films and 100 nm
silicon backing, the unframed silicon advantage in binding per mass is
1.00558. The frame crossover is 7.24 mg/m². For normal force per mass
the corresponding values are 1.14683 and 242.78 mg/m². In between,
the ranking depends on the objective. The small binding margin makes
it sensitive to density and dielectric uncertainties. The crossing
uses equal combined frame mass per area for the two stacks. Different
stiffness requirements can invalidate that assumption.

The earlier 4.39 ratio uses half-space optics and equal thickness with
the density ratio of simulated cells. The current stack uses explicit
films, a backing and different illustrative bulk densities. A difference
between those ratios combines all three changes. The force gradient uses
fixed physical layers and an assumed balanced gap. Neither material
supplies the rest of a conserved stress tensor by this comparison.

## Passive closure and numerical scope

With zero preload, spring balance at a chosen gap requires kx = P.
Here k is stiffness per area, x is total closure and P is attractive
pressure magnitude. For local stability k exceeds G = −dP/dd, so x
must lie below P/G. At a 100 nm gap the same backed films give marginal
closures of about 28.2 nm for gold and 25.9 nm for silicon. Gold needs
higher stiffness yet tolerates more balanced deflection because its
pressure also increases. These are local limits for a single spring.
A global pull-in calculation requires the full load path and geometry.

The script scans 65 log-spaced gaps from 5 to 300 nm at 8, 12 and 16
nodes per panel. Each order yields 14 sign changes across the 16 cases.
The largest root spread is below 3 × 10⁻⁸ nm. The scan can miss tangent
roots and pairs inside a single interval. All orders share the K = 33
cutoff and dispersion laws. Silicon tends to 1.035 in the fitted model,
whereas the physical infinite-frequency limit is one. The smallest
gaps particularly stress the local and interband assumptions. The table
measures model behavior and quadrature sensitivity only.

## Formal connection

The theorem `support_threshold` gives the frame comparison with D = A/S
and s = H/S. The local spring criterion uses the positive stiffness
condition in `mechanical_decay` after dividing stiffness and gradient by
the same effective mass per area. Both results belong to gororoba-math,
`lean/GororobaMath/Relativity/CataldoComposite.lean`, commit
`426fa36500150e154aea12f8f3fd09b65e90a62f`, SHA256
`1d75835d2890c8257e9c4437a3b872e30de94386324db8be32527e34ff89bdbf`.
The proof applies to real inputs. The floating-point integration remains
a separate numerical calculation.
