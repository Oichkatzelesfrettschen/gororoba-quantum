# Review of the exotic-source bounds (pull request 1206)

Pull request 1206 adds `scripts/cataldo_exotic_source_bounds.py`, its record and prediction under
[docs/evidence/cataldo-exotic-sources/](../../../evidence/cataldo-exotic-sources/README.md), and the section
"Exotic sources, species caps and small throats" of
[the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md). The change is tier T3
(hard numerics, 771 lines, gate files). The owner chose the pair alone: `codex` (gpt-6.2-sol, high effort,
read-only sandbox) as reviewer and `agy` (`gemini-4-neon-high`) as red-teamer, on one brief of ten claims with
falsifiers, at head a6f1e76f3. Both readers were limited to reading and hand arithmetic. The Advisor reviewed last.
The raw reports carry local paths and stay outside the repository; this record lists each finding.

## Findings and dispositions

1. The CMS limit of 10.1 TeV bounds the minimum mass of semiclassical black holes in large-extra-dimension
   benchmarks, scanned apart from the fundamental scale, not a species cutoff (codex, agy). **Fixed in d53f56580**: the
   cap is illustrative and conditional on a species cutoff at or above 10.1 TeV, and the reduced-Planck-mass value
   5.81e28 stands beside it.
2. A black hole of a hidden-species theory decays mostly into hidden species and escapes a visible search (agy).
   **Refuted:** Dvali and Redi expect collider black holes to decay predominantly into the Standard-Model copy that
   produced them (arXiv:0710.4344, abstract and preprint p. 3). The first fix adopted this finding; the Advisor
   caught it, and the correction is in the commit that adds this paragraph.
3. The MMP lengths used one-flavor Einstein-Maxwell inputs with alpha_EM, where Sec. 8 takes the running
   hypercharge coupling and N_f = 54, and Eq. 5.20 gives the throat length as pi ell (codex, agy). **Fixed in
   d53f56580**: the record labels them one-flavor scale markers, adds pi ell and the 54-flavor division, and the note
   drops the 0.23 m length. The page citations held (codex, agy). Eq. 5.20 makes pi ell the effective length a
   two-dimensional field sees and the crossing time in the asymptotic time coordinate, not a proper length (Advisor,
   read on the page); the record names it so.
4. The flux-conservation check certifies nothing at low k r0, where 1 - R lies below float resolution, and the free
   control solved a separate equation (codex, agy). **Fixed in d53f56580**: the flux sum is checked from k r0 = 0.1, the
   free control runs through the production matching, a mutant with the left-side chain-rule sign flipped must
   fail it, and a halved match radius must agree to 1e-6.
5. The Maxwell l = 1 coefficient has a closed form, T = 16 (k r0)^6/(16 (k r0)^6 + 81 pi^2), coefficient
   16/(81 pi^2) = 0.0200141 (codex, agy). **Fixed in d53f56580**: the script checks both analytic laws at k r0 = 0.001
   (ratios 1.000019 and 1.000009). The note's "one factor per centrifugal barrier" misdescribed l = 0, which has no
   centrifugal term (codex, agy); it is withdrawn, and the exponent 4l + 2 stays a measured pattern for l = 0 and 1.
6. The Planck signal rows applied the omega = 1 (Ellis) law at the omega = 3 Garattini radius (codex, agy).
   **Fixed in d53f56580**: they take the omega = 1 radius 0.587 l_P, giving 9.4e-40 (scalar) and 2.5e-118 (photon).
7. "The helium shortfall is unchanged" at the femtometer was false: the need grows as r0^-2 (codex, agy). **Fixed in
   d53f56580**: the record gives the femtometer ratio 6.5e-67.
8. The Hochberg-Popov-Sushkov sizes were cited without their qualifications (codex, agy). **Fixed in d53f56580**.
9. The Maldacena-Stanford-Yang bound is parametric and protocol-specific (codex, agy). **Fixed in d53f56580**: "at most
   of order", restricted to the boundary-coupled protocol.
10. The Planck-throat prose ("admits no experiment") and the 4.7 bits as an information capacity exceeded the
   calculation (codex). **Fixed in d53f56580**.
11. The film value is a force per area from Hasenbusch Eqs. 3 and 13, with theta_min from Eq. 19, not a free-energy
    density or a negative T_00 (codex, agy). **Fixed in d53f56580**; the prediction's wording stays as recorded, and the
    README notes it.
12. The Caupin-Balibar appendix (p. 10) corrects the spinodals to -3.1534 and -9.6435 bar (agy). **Fixed in
    d53f56580**: the 3He threshold reads 3.51e-12 kg/m^3; the 3.4e-12 bound of the first version admitted values below
    the threshold (codex).
13. `nec_holds` rejected rho c^2 + p = 0 (codex, agy). **Fixed in d53f56580**, with a mutant for equality.
14. `--check` compared decoded text, and `json.dumps` admitted NaN (codex, agy). **Fixed in d53f56580**: bytes compare,
    `allow_nan=False`.
15. The README misstated the precision, used "Measured" for computed results, and left the Newtonian-separation
    input of P2 without an outcome (codex, agy). **Fixed in d53f56580**.
16. "The one construction without exotic matter" overreached; Fu, Grado-White and Marolf (arXiv:1807.07917)
    describe a wider class (agy). **Fixed in d53f56580**.
17. Missing mechanisms from other domains: the QCD vacuum and a squeezed mode (codex, agy). **Fixed in d53f56580**: the
    record computes the bag-constant and squeezed-mode scales, and the note states why a Lorentz-invariant vacuum
    saturates the null energy condition. Phantom dark energy, non-minimal coupling and moving mirrors (agy) are
    **Boundary:** the note's section 4 already bounds the Ford-Roman domain, and none supplies a source.
18. `sig()` cannot guarantee byte stability at a rounding edge (codex, agy). **Boundary:** the runner-image binding
    guards the replay; the README states the limit.
19. `ordered_map` load balance (agy) and the serial gate allocation (codex). **Boundary:** about 22 s either way.
20. Conjectures. The omega = 3 scalar coefficient 0.205 (codex, agy, derived independently), a general-l law (agy),
    a logarithmic correction to the scalar law (codex), and a supernova-cooling bound on light species (agy).
    **Boundary:** recorded in the note as open hypotheses (a) to (d) with falsifiers.

Both readers confirmed the helium arithmetic, the species identity 0.983639, the ADM-energy ratio 2.9026, the
femtometer scalings, the left-side matching sign, the page citations of MMP, and the commit order of the prediction
record.

## Advisor

The Advisor read every finding and its disposition at head a7fcb0140. It confirmed the dispositions except one: the
hidden-species decay reason of item 2, which the Dvali-Redi text contradicts. It also had three reviewer-supplied
citations opened on the page before they stand: the Hochberg-Popov-Sushkov plotted solution at r(0) near 0.02 l_P
with a redshift that approaches no constant (preprint pp. 7-8), MMP Eqs. 5.20 and 7.58, and Hasenbusch Eqs. 3 and
13. All three read as cited. It had the reviewer attributions removed from the note, the bag constants labeled as
reference values, and the four hypotheses carried into the plan record as an open step.

## Pytest contracts (pull request 1212)

`tests/scripts/test_cataldo_exotic_source_bounds.py` adds six fast contracts for the script, which had only its
self-test and replay gates. Tier T1: `agy` on `gemini-4-neon-low` read the test against five claims with falsifiers
and confirmed the tolerances by hand (scalar 7.0e-5 and Maxwell 3.1e-5 from their matched laws at k r0 = 2e-3). Its
two findings are fixed: the species test now pins the femtometer count to the record (3.70384e39), since the
prefactor cancels from the ratios it checked, and the helium test requires both isotopes. Planted mutants (a doubled
scalar curvature term, a strict inequality in the null-energy check, a prefactor of 9 for 90) each fail a test.
