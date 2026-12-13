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
