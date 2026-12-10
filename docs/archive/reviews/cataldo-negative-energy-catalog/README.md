# Review of the negative-energy catalog and the independent intercept (pull request 1216)

Pull request 1216 adds the 60-digit omega = 1 solver, the N_eff bound on a dark sector, the hypercharge envelope at a
femtometer and the `catalog` section to `scripts/cataldo_throat_hypotheses.py` and
[its record](../../../evidence/cataldo-throat-hypotheses/README.md), and the section "Negative energy by mechanism,
and the gap ledger" of [the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md). The
change is tier T3 (hard numerics, 774 lines at the first head). The pair ran at high on one brief of twelve claims
with falsifiers, at head af85f89ea: `codex` (gpt-6.2-sol, read-only sandbox, connected apps and plugins off) as
reviewer and `agy` (`gemini-4-neon-high`) as adversarial reviewer, both limited to reading and hand arithmetic.
Both left the tree unchanged. The raw reports carry local paths and stay outside the repository; this record lists
each finding.

## Findings and dispositions

1. Planck's applicable bound for Delta N_eff > 0 is the one-tailed 0.30 of Sec. 7.5.2, not the Eq. 67b edge 0.284,
   and Eq. 65 reads free-streaming radiation (codex, agy). **Fixed**: the record keeps both rooms, the ceilings move
   to 0.5558 and 0.3451 (predicted in addendum 4), the flavor count stays two, and the note marks the temperature
   limits conditional on the relic model.
2. The mass ceiling was compared with today's photon temperature (codex). **Fixed**: the record compares it with the
   dark temperature at recombination, 0.085 eV, a ratio of 1.0e-5 at g_D N_D = 1.
3. The hypercharge numbers do not close the ordinary-magnetic-field variant, which MMP place at r_e well below the
   electroweak length (codex, agy; MMP p. 26). **Fixed**: the note calls the numbers the rotating hypercharge
   envelope at Omega l = 1, states that a femtometer throat lies outside the ordinary-field variant by construction,
   and keeps its spectrum and stress open; the record key is `hypercharge_envelope_at_femtometer`.
4. The fit model R = d + e s + f s ln(1/s) is misspecified; the expansion has e = 8/3, no s ln(1/s) term and a
   leading s^2 ln^2(1/s) correction (agy, analytic; codex, a dyadic combination that cancels s and s ln(1/s)).
   **Fixed** by a re-analysis predicted in addendum 4: the four-term fit gives d - d_closed = 9.65e-13 and
   e - 8/3 = -1.5e-6; the 2.2e-8 gap of addendum 3 is now called the observed fit gap.
5. The quoted solver agreement outruns its convergence evidence: the stopping rule is a heuristic and no remainder
   bound exists (codex). **Fixed** by refinement rows: 50 and 75 digits, matching radii 150/s and 200/s and a halved
   step cap leave R at s = 1e-6 unchanged in double precision; the self-test now requires the two DOP853
   comparisons within 1e-9 and the refinements within 1e-8. The stopping rule stays a heuristic (boundary).
6. The fast tests miss a dropped Jost series: at s = 0.1 the correction falls below the test tolerance (agy).
   **Fixed**: a test propagates Taylor steps from the Jost solution at x = 120 to x = 100 at s = 1 and requires
   1e-40 agreement, while the plane wave misses by 1.67e-7. Addendum 4 had named x = 20 to 15, where the asymptotic
   series diverges before 60 digits; the README records that deviation.
7. "Violates no energy condition" for a Lorentz-invariant vacuum is wrong: a positive density violates the strong
   condition and a negative one the weak (codex, agy). **Fixed** in both passages.
8. "Never to a species" sits beside the ghost exception; the Higgs curvature coupling is unmeasured; Barcelo and
   Visser's solutions flip the effective Newton constant; "the one known" four-dimensional construction ignores the
   constructions the note cites (codex, agy). **Fixed**: the thesis is restricted to positive kinetic terms, and the
   other three sentences are rewritten.
9. Measured light observables were read as local energy densities, the scalar Ford-Roman bound stood for light, and
   the dynamical Casimir output carries no single-mode extremum (codex, agy). **Fixed**: the conversions are marked
   [I], the photon factor 2^(1/4) is stated, and the comparison is named a density and width comparison.
10. Citations: arXiv:2411.07379 for a 2016 letter looked wrong, and four abstracts were unopened (agy). **Refuted**
    for the identifier: the arXiv metadata of 2411.07379v2 carries doi:10.1103/PhysRevLett.117.110801 and journal
    reference Phys. Rev. Lett. 117, 110801 (2016), a 2024 deposit; the source string now says so. The abstracts of
    1611.06773, 1105.4714 (about 11 GHz), gr-qc/0009028 (<phi^2> only) and gr-qc/9908029 were read and support the
    note's wording.
11. Rounded catalog targets miss the 1e-3 window, and a receipt claimed agreement to 2e-4 (codex, agy). **Fixed**: the
    README marks the plate spacing and the Bohr ratio as missed at the stated tolerance, with the prediction's
    rounding as the cause, and a new receipt replaces the claim.
12. The order-G boundary mixed amplitude and rate (codex). **Fixed**: pair emission has an amplitude of order G and a
    rate of order G^2.
13. Smaller items: the docstring key name, the disposition word of the femtometer comparisons, the "largest
    Standard-Model throat" phrase, the section 4 falsifier's sign, and the receipts' line counts (codex, agy).
    **Fixed**. The absolute floor in the Taylor stopping scale keeps 46 or more digits at s = 1e-6 (agy) and stays
    as written (boundary: it matters only below s of about 1e-30).

## Symbolic route

codex derived the intercept by hand: the even-potential Wronskian gives T = s^2/|f(0) f'(0)|^2, the outer real
solution carries the tail integral whose small-z constant is 1/(6 z^2) + (2/3)(gamma + ln 2z) - 5/12, and the inner
solution carries I = int_0^inf (v^2 - 1) dt = (pi/6)(4 ln 2 - 1) with v = sqrt(1 + x^2)(pi/2 - arctan x) and the
constant 8/9 of int_0^x a v dt - x^2/2 - (2/3) ln x. Matching gives D = (8/3) ln(1/s) + 50/9 - (8/3) gamma
- (16/3) ln 2 + o(1). The three constants were checked by exploratory quadrature outside the record: I to 25 digits
at 50 digits in the angle variable, 8/9 to 7e-14 at x = 1e6, and the outer constant with a gap of 1.05e-4 at
z = 1e-4 and 1.02e-6 at z = 1e-6, shrinking in proportion to z. agy proposed the angle variable theta = arctan x, in
which the equation reads v'' + s^2 sec^4(theta) v = 0. A machine-checked symbolic assembly stays open.

## Leads

Both reviewers named catalog leads (horizon states, compact-dimension Casimir energy, accelerating mirrors, the
Scharnhorst effect); the note lists them as leads not computed here.
