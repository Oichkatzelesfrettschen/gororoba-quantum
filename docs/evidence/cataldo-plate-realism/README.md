# Plate realism: Lifshitz factors of gold and silicon, and a perforated sheet

`scripts/cataldo_plate_realism.py` writes [factors.json](factors.json) with `--out` and compares it byte for byte
with `--check`; `--self-test` refuses eight mutants. The [prediction record](prediction.md) was committed before
the script existed. The record answers items E2, E3 and E7 of the
[engineering note](../../notes/topics/casimir-wormhole-engineering-materials.md).

**Evidence class.** Numerical quadrature of the zero-temperature Lifshitz formula for model plates, with no
measurement. Each double integral is a fixed tensor Gauss-Legendre rule on dyadic panels in python-flint ball
arithmetic at 128 bits. The balls bound the rounding. The truncation is estimated, with no bound: a value is written
at four significant digits once a 12-node and a 16-node rule give the same string and lie within one part in 1e10
of each other. Beyond `K = 33` every `|r_p|` is at most 1, so the omitted parts of `eta_E` and `eta_F` lie below
5e-26 and 1.1e-24. The record holds strings, integers and booleans and no float. The models set the physical
accuracy: a local permittivity with no interband term for gold, no spatial dispersion, zero temperature, and a perforation homogenized to a sheet conductance. The
E7 rows compare quoted numbers with numbers read on a page.

## Sources opened on the page

Each arXiv PDF is the exact version named, identified by sha256; reading copies stay outside this tree.

| Source | Version read | sha256 | Read |
|---|---|---|---|
| Lambrecht and Reynaud, *Casimir force between metallic mirrors*, Eur. Phys. J. D 8, 309 (2000) | [arXiv:quant-ph/9907105v2](https://arxiv.org/abs/quant-ph/9907105v2) | `395c3e2bb1ee093d84db8f5e1a4dc1cf2d596e9e3258f911eef4777f482ec74b` | pp. 2 to 6 and 8: eqs. 5, 9 to 11, 13 to 15 and 18, the Drude parameters, table 20, appendix B with table B1 |
| Pirozhenko and Lambrecht, *Influence of slab thickness on the Casimir force*, Phys. Rev. A 77, 013811 (2008) | [arXiv:0801.3392v2](https://arxiv.org/abs/0801.3392v2) | `95cb8a38b326f32ca98ac942da3929be34abcc5fec8fa4c7cd05dae7fc71049e` | p. 3: eq. 6 and the silicon parameters |
| Drosdoff and Woods, *Casimir forces and graphene sheets*, Phys. Rev. B 82, 155459 (2010) | [arXiv:1007.1231v1](https://arxiv.org/abs/1007.1231v1) | `dc8ca88b32aefd575574be5dfa25e85eeface2b9a7b209c688821e79a8cf52bd` | pp. 7, 11 and 12: the sheet conductance, eqs. 30 to 33, the ratio 0.00538 |
| Castro Neto, Guinea, Peres, Novoselov and Geim, *The electronic properties of graphene*, Rev. Mod. Phys. 81, 109 (2009) | [arXiv:0709.1163v2](https://arxiv.org/abs/0709.1163v2) | `511bb6291782619c7eac6c8fc8461eb5aa5345727a1914656bb41bc0b5b604bb` | pp. 2, 4 and 12: the carbon-carbon distance and the interlayer spacing |
| Visser, Kar and Dadhich, *Traversable wormholes with arbitrarily small energy condition violations*, Phys. Rev. Lett. 90, 201102 (2003) | [arXiv:gr-qc/0301003v2](https://arxiv.org/abs/gr-qc/0301003v2) | `0f351cbc271ddaf20dfbbb0c5b4adff423b45f50866eac8677e328a68633e296` | pp. 2 and 3: eqs. 9, 13 and 21 |
| Lee, Wei, Kysar and Hone, *Measurement of the elastic properties and intrinsic strength of monolayer graphene*, Science 321, 385 (2008) | [doi:10.1126/science.1157996](https://doi.org/10.1126/science.1157996), publisher PDF | `50b9ab52890f8e95ee5f50df219eaeea5abcb0baea85ce1cc6bf9bad39424686` | pp. 385, 386 and 388: the abstract, the effective thickness `h = 0.335 nm`, the intrinsic strength 42 N/m and the intrinsic stress 130 GPa |

## E2: reduction factors of real plates

`eta_E` multiplies the ideal energy per area `-pi^2 hbar c / (720 a^3)` and `eta_F` the ideal normal stress.

| Plate | Gap | `eta_E` | `eta_F` |
|---|---|---|---|
| gold, plasma model | 10 nm | 0.1099 | 0.07918 |
| gold, plasma model | 30 nm | 0.2563 | 0.1965 |
| gold, plasma model | 100 nm | 0.5253 | 0.4424 |
| gold, plasma model | 300 nm | 0.7702 | 0.7104 |
| gold, Drude model | 10 nm | 0.1093 | 0.07886 |
| gold, Drude model | 30 nm | 0.2541 | 0.1953 |
| gold, Drude model | 100 nm | 0.5174 | 0.4366 |
| gold, Drude model | 300 nm | 0.7562 | 0.6977 |
| silicon | 10 nm | 0.1128 | 0.08701 |
| silicon | 30 nm | 0.2070 | 0.1788 |
| silicon | 100 nm | 0.2817 | 0.2700 |
| silicon | 300 nm | 0.3011 | 0.2990 |

**Verdict: the claim of E2 holds for the three model plates.** Every factor lies between 0 and 1, `eta_F` lies below `eta_E` in every row, and each
of the six sequences rises with the gap, so the reduction deepens as the gap falls from 300 to 10 nm. At 10 nm a
gold or a silicon pair holds 11 percent of the ideal energy per area and 8 to 9 percent of the ideal stress. The
ideal-plate rows of the budget record are therefore upper bounds on these plates by the factors above.

- The Drude value lies below the plasma value at every gap, by 0.4 to 1.8 percent across 10 nm to 3.0 um.
- Silicon stays below its static limit, the constant-permittivity factor 0.3045 at 11.87, and reaches 98.9 percent
  of it at 300 nm, where `omega_0 a / c` is 6.6 and the response is nearly static.
- Against the measured-data gold of Lambrecht and Reynaud (table 20, two digits, stated numerical error 1.5 percent
  in `eta_F` and 2 percent in `eta_E`):

| Gap | table `eta_F` / `eta_E` | plasma model | Drude model |
|---|---|---|---|
| 0.1 um | 0.48 / 0.55 | 0.4424 / 0.5253 | 0.4366 / 0.5174 |
| 0.5 um | 0.81 / 0.85 | 0.8058 / 0.8490 | 0.7909 / 0.8335 |
| 3.0 um | 0.96 / 0.97 | 0.9623 / 0.9715 | 0.9474 / 0.9575 |

  At 0.1 um both models lie below the table by 0.025 to 0.043, which is 4 to 9 percent: beyond the stated
  numerical error, and inside the spread of up to 10 percent that the same authors find between two treatments of
  the optical data of copper (appendix B, table B1, p. 8). At 0.5 and 3.0 um the plasma rows agree with the table
  within its rounding of 0.005, and the Drude rows lie 0.012 to 0.019 below it. Inference for the 0.1 um deficit:
  the table integrates measured optical data, and interband absorption added to a fixed free-electron response
  raises the permittivity at imaginary frequency through the dispersion relation (eq. 18); Lambrecht and Reynaud
  p. 5 place the departure from the Drude form at photon energies of a few eV, and `hbar c / a` is 2.0 eV at
  0.1 um. The tabulated spectrum need not differ from either model by such an addition alone, so a replay with
  tabulated optical data decides it, and factors.json holds none. Hypothesis: the free-electron rows at 10 and 30 nm
  carry an underestimate of the same sign, since the imaginary frequencies that weigh there lie higher still;
  spatial dispersion acts at 10 nm besides, and no row models it.

## E3: a perforated sheet

Geometry: circular holes of area fraction `1 - f` in the coated-disk arrangement, every radius far below the gap.
One coated disk leaves a uniform outside field undisturbed, so the arrangement conducts statically as `g sigma` with
`g = f / (2 - f)` exactly; the script derives it from the three boundary conditions. The model takes `g sigma(i xi)`
at every imaginary frequency, an assumption whose limits the Scope paragraph states. The gain is
`eta_E(g S) / (f eta_E(S))`: the energy of the perforated sheet over the energy of the whole sheet of the same model,
per unit of remaining mass, with rim and support mass set to zero. That choice favors the perforated sheet, so
each gain is an upper bound in that respect.

| Sheet model | whole-sheet `eta_E` | f = 0.9 | 0.7 | 0.5 | 0.3 | 0.1 |
|---|---|---|---|---|---|---|
| graphene, constant conductance `e^2 / (4 hbar)` | 0.005383 | 0.9103 | 0.7719 | 0.6700 | 0.5918 | 0.5300 |
| plasma sheet, W = 0.001 | 0.01156 | 1.005 | 1.048 | 1.155 | 1.400 | 2.294 |
| plasma sheet, W = 0.01 | 0.03661 | 1.005 | 1.047 | 1.153 | 1.398 | 2.291 |
| plasma sheet, W = 0.1 | 0.1187 | 1.000 | 1.035 | 1.133 | 1.368 | 2.236 |
| plasma sheet, W = 1 | 0.4033 | 1.006 | 1.041 | 1.125 | 1.328 | 2.106 |
| plasma sheet, W = 10 | 0.8409 | 1.075 | 1.269 | 1.560 | 2.065 | 3.452 |

`W = a n e^2 / (2 eps_0 m c^2)` is the one number of a lossless sheet of areal carrier density `n` at gap `a`.

**Verdict: the claim of E3 depends on the sheet model.** The note claims that perforation lowers the energy at
least as fast as the mass, a gain of at most 1.

- It holds on the graphene model at the five fill fractions: gains 0.53 to 0.91, each within 1 percent above
  `1 / (2 - f)`. A graphene pair holds 1/185.8 of the ideal energy on this model. The constant conductance is
  the source's form for photon energies up to 3 eV (Drosdoff and Woods p. 12); `hbar c / a` stays below 3 eV
  above about 66 nm, but the integral samples higher frequencies at every gap, so the factor is a value of the
  constant-conductance model.
- It fails on the plasma-sheet model: 24 of the 25 tested cells gain, up to 3.452 at W = 10 and f = 0.1. The cell
  W = 0.1, f = 0.9 falls just below break-even: the enclosures of its quadrature sums lie under 1 on both rules,
  its string reads 1.000, and the independent float integrator of the test file, in other coordinates, gives
  0.9999905.
- Every tested gain stays below 10, so the second half of the falsifier, a gain of a decade or more, is unmet on
  the tested cells. Each gain is a ratio inside its own sheet model: a plasma-sheet gain multiplies the plasma
  sheet's own baseline, so none recovers any part of the factor 3.2e14 that a graphene pair misses at 10 nm.

Mechanism. Write `p` for the logarithmic slope of `eta_E` in the sheet strength, averaged between `g W` and `W`.
The gain is `g^p / f` by definition, so a perforation at fill fraction `f` gains exactly when `p` lies below
`p*(f) = log f / log(f / (2 - f))`, which runs from 1/2 at `f = 1` to 1 at `f = 0`: 0.5250, 0.5762, 0.6309,
0.6941 and 0.7820 at the five fill fractions. A sheet whose energy grows no faster than the square root of its
strength gains at every fill fraction; a sheet whose energy is linear in its strength loses at every one. Graphene
has `p` between 0.993 and 0.998. The plasma sheet has `p` = 0.500 at W = 0.001, where the gain equals
`1 / sqrt(f (2 - f))` to four digits; `p` lies above 1/2 at W = 0.01 and 0.1, reaching 0.5251 at the break-even
cell; at W = 1 it stays above 1/2 at fill fractions 0.7 and below, 0.531 at most, and reads 0.4951 at f = 0.9; it
falls to 0.16 to 0.36 at W = 10 as the sheet saturates toward an ideal mirror. The record holds `p` and `p*` for
every cell, and each gain equals `g^p / f` of its written `p` within 1e-3.

Why the plasma sheet exceeds 1/2, from the hand derivations of both local reviewers and the independent float
integrator of the test file at W = 0.1 against `9 W / 11`. With `s = sqrt(W / K) u`, the TM energy over
`sqrt(W)` depends on W only through the upper limit `sqrt(K / W)`, which falls as W grows, so the TM slope lies
below 1/2 at every W (0.480 there). The TE energy grows as `W^2` at weak strength (slope 1.650 there), and net of
the TM cut it adds `(60 / pi^4) W^2`, so `p` approaches 1/2 from above and crosses `p*(0.9)` near W = 0.1. A
positive sheet rescaled by a constant factor has a local slope between 0 and 2, so each gain of such a sheet lies
between `f / (2 - f)^2` and `1 / f`; a weak oscillator sheet `S = lambda Omega / (1 + Omega^2)` reaches slope 2
(energy ratio 3.994 between lambda = 1e-3 and 5e-4).

Scope. The statement covers the fill fractions 0.9, 0.7, 0.5, 0.3 and 0.1, the two sheet models and the five
strengths, and nothing wider. The coated-disk value is the static in-plane conductance. It carries over to the
response at imaginary frequency only while the rim charge screens on the scale of the largest disk radius
`c_max`, which needs `sigma / (2 eps_0 xi c_max)` large at the frequencies that carry the energy, and while the
induced curl stays small, which needs `c_max` far below `a / max(1, W)` for the plasma sheet. The TE modes of a
weak sheet fail the first condition, so the TE share of the energy carries an error of the homogenization. The
arrangement needs disks of every size down to the scale where a local conductance fails, so it has no single hole
period, and no error bound of order radius over gap follows; a periodic lattice of holes needs its own scattering
calculation. In the opposite limit of patches far larger than the gap each sheet acts as its mask: registered
identical masks overlap on a fraction `f` and keep the gain at 1, and independently placed masks overlap on `f^2`
and give `f`. The `fill_for_conductance` mutant of the self-test checks the conductance substitution and models
neither limit. A sheet with a relaxation rate behaves otherwise: a float probe of the [review record](../../archive/reviews/cataldo-plate-realism/README.md) gives losses at
W = 0.01 once the rate reaches `sqrt(W)`, and factors.json holds no relaxed sheet. Rim mass, support mass and the
response of the edges are outside the model.

## E7: literature values

The budget record lists four inputs under `unverified_inputs`; that key keeps its name because the record keeps its
bytes. Each input and each reading named by item E7 now stands beside a page:

| Quoted value | Page value | Ratio, quoted over page | Outcome |
|---|---|---|---|
| graphene pair areal mass 1.526e-6 kg/m^2 | 1.521e-6 kg/m^2: two carbon-12 atoms a cell of area `(3 sqrt(3) / 2) d^2`, two sheets, `d` = 1.42 A (Castro Neto et al. pp. 2 and 4) | 1.003 | cited; derived from the page |
| graphite interlayer spacing 0.335 nm | 3.4 A (Castro Neto et al. p. 12) | 0.9853 | cited; inside the 5 percent of the falsifier, the page printing two digits |
| stress-matched gap 0.3002 nm as the order of a lattice spacing | lattice constant `sqrt(3) d` = 0.2460 nm and the spacing 0.34 nm | 1.221 and 0.8831 | cited; the gap lies between the two lengths |
| graphene strength 1.3e11 Pa | Lee et al. p. 388: intrinsic strength 42 +/- 4 N/m and intrinsic stress 130 GPa at the effective thickness 0.335 nm, the graphite spacing (p. 386) | 1.000; 1.037 against 42 N/m over 0.335 nm = 1.254e11 Pa | cited; a sheet strength over the graphite spacing, the article's own convention |
| the volume integral of Visser, Kar and Dadhich as the measure of section 2 | eq. 9, `dV = 4 pi r^2 dr` on both sides of the throat; eq. 13, the integral of `rho + p_r` in that measure; eq. 21, its limit zero | same quantity as the two-sided coordinate-volume budget of the note | cited; the note's hypothesis that the limit omega to -1 is that regime stays a hypothesis |

No value is withdrawn.

## Outcome against the prediction

| Claim | Predicted | Result | Verdict |
|---|---|---|---|
| E2 ranges | six rows of ranges for `eta_F` and `eta_E`, 12 cells | 9 cells inside; gold plasma `eta_F` at 100 nm is 0.4424 against 0.45 to 0.60; silicon at 300 nm is 0.2990 and 0.3011 against 0.18 to 0.29 and 0.20 to 0.29 | failed in 3 of 12 cells |
| E2 order | factors in (0, 1), rising with the gap, `eta_F` below `eta_E` | all 12 rows and 6 sequences | held |
| E2 relaxation | Drude below plasma by less than 3 percent | 0.4 to 1.8 percent | held |
| E2 silicon limit | below the static limit, itself 0.25 to 0.33 | limit 0.3045; four gaps below it | held |
| E2 measured-data gold | model rows at or above the table, within 0.01 at 3.0 um and 0.12 at 0.1 um | below the table at 0.1 um by 0.025 to 0.043, inside the 0.12; plasma within 0.005 at 0.5 and 3.0 um; Drude 0.012 to 0.019 below, 0.0126 and 0.0125 at 3.0 um | failed in direction, and in magnitude for the Drude rows at 3.0 um |
| E2 controls 1 to 5 | perfect mirrors within 1e-20; polylogarithm form within 1e-12 and 0.204, 0.223; short-gap and long-gap laws within 1 percent; identity within 1e-6 | all pass on the 16-node rule: the short-gap ratios read 0.9999 and 1.000 in force and 0.9996 and 1.000 in energy at `a / lambda_P` of 1e-3 and 1e-4, the long-gap ratio 0.9993, the coefficient 1.193 | held |
| E2 mutants | four refusals, each by a named control | TE dropped (on perfect mirrors and on a constant permittivity), permittivity on the wrong term, permittivity at the real frequency and the force weight `K^3` in the energy integral are each refused; a fifth mutant, the finished force factor copied into the energy, is refused too | held |
| E3 graphene | 0.00538; gains 0.91, 0.77, 0.67, 0.59, 0.53 within 2 percent above `1 / (2 - f)` | 0.005383; 0.9103, 0.7719, 0.6700, 0.5918, 0.5300 | held |
| E3 plasma sheet, small strength | 1.005, 1.05, 1.15, 1.40, 2.29 | 1.005, 1.048, 1.155, 1.400, 2.294 at W = 0.001 | held |
| E3 plasma sheet, every gain above 1 | 25 cells above 1 | 24 above; W = 0.1, f = 0.9 below 1, its string 1.000 | failed in 1 of 25 cells |
| E3 plasma sheet, rising with W | each fill fraction rises with W | each dips near W = 0.1 to 1 and rises at W = 10 | failed |
| E3 plasma sheet, below `1 / f` | every gain below `1 / f`, so below 10 | largest 3.452 | held |
| E3 controls | 0.00538; strong sheet in (0.9999, 1); coated-disk algebra; two mutants | 0.005383; inside the interval; `(1 - phi) / (1 + phi)`; see below; a weak plasma sheet's `eta_F / eta_E` within 1e-3 of 5/6, with its mutant, added after review | held, one mutant replaced |
| E7 | areal mass within 1 percent; spacing within 5 percent; gap between the two lengths; two readings cited or withdrawn | 0.3 percent; 1.5 percent; between; both cited | held |

What the failures show:

- The hand estimates interpolated between the short-gap and long-gap laws. Their lower end for gold at 100 nm lies
  0.0076 above the computed `eta_F`, and they missed how close silicon at 300 nm sits to its static limit.
- The direction of the measured-data comparison was predicted from the reflectivity at real frequencies. The
  Lifshitz integral reads the permittivity at imaginary frequency, which absorption added to a fixed response
  raises, and the measured-data factors sit above the free-electron models (an inference, stated in section E2).
- The prediction took the plasma-sheet exponent to stay at 1/2 until saturation lowers it. The TE turn-on raises it
  to 0.531 between W = 0.01 and W = 1, enough to cancel the second-order gain at a fill fraction of 0.9.
- The force-weight mutant of the prediction first ran as a copy of the finished force factor; the self-test now runs
  both.
- The mutant named in the prediction for the sheet, the two amplitudes exchanged, tests nothing: the factors sum
  over the two polarizations, and the exchange leaves the sum unchanged. The self-test exchanges K and Omega inside
  `r_TM` instead, which the 0.00538 control refuses.
- The prediction called the two-rule comparison a bound on the truncation. It is an estimate: two rules on the same
  panels can share an unresolved feature. The independent float integrator of the test file, on global rules in
  other coordinates with another endpoint treatment, reproduces every half-space string at 384 nodes and moves by
  less than 1e-9 from 192 nodes; the [review record](../../archive/reviews/cataldo-plate-realism/README.md) reads a
  move of at most 1.4e-13 from 384 to 768 nodes.

## Replay

    "$PYTHON" -B -W error scripts/cataldo_plate_realism.py --check docs/evidence/cataldo-plate-realism/factors.json
    "$PYTHON" -B -W error scripts/cataldo_plate_realism.py --self-test

Gates `core-record-check-11` and `core-self-test-10` of `ci/gates.json` run them through the in-process CLI
tests, in 92 s and 21 s on one worker; `tests/scripts/test_cataldo_plate_realism.py` holds 36 bounded tests: the
amplitudes and two permittivities at single points, the exact algebra, the enclosure helpers, 24 refusals of
`validate`, and the independent float integrator, which shares no code with the script. The record replays byte for byte on x86-64 (Zen 4) under Python
3.14.7 with python-flint 0.9.0. Under QEMU user emulation of linux/aarch64 (neoverse-n1, the aarch64 wheel of
python-flint 0.9.0, one worker) the producer of commit 319981306 wrote the same bytes in 1478 s and passed its
self-test; native arm64 is read only through the hosted arm lanes, which run the bounded tests and no replay.

Deterministic: zero random draws, zero network calls.
