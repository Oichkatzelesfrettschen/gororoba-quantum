# Review of the engineering and materials note of the Casimir-like wormhole

The change adds [the engineering note](../../../notes/topics/casimir-wormhole-engineering-materials.md), its
arithmetic record under `docs/evidence/cataldo-engineering-budget/`, one map row and the plan steps that own its open
items. Its tier is T3: 420 changed lines exceed the bound of 300, which admits the top tier by line count alone, so
the tier script was not run. The standing pair read [one brief](brief.md) on head 017def312: `codex` (gpt-6.2-sol,
high, read-only sandbox, connected apps and plugins off) and `agy` (`gemini-4-neon-high`), both limited to reading
and to hand arithmetic. The `agy` run script ended with its tree-changed status: one branch-tracking entry of
another branch changed value in the shared repository configuration during the run. The work tree status was
unchanged and the report was complete; the rerun that the run script prescribes for that status was not run.
Offered further readers, the owner chose the pair alone. The Advisor read the reconciliation and the fix commit
b9cb73266 last; commit b1831fbcb holds the fixes for its findings.

## Findings and dispositions

Fifteen ranked findings, seven from codex and eight from agy, with their audits of items E1 to E7, map onto the
items below. Each derivation a fix adopts comes from a reviewer report; the session checked it against the cited
record, and the Advisor rederived it.

1. The control verdict exceeds the light-travel bound (codex 1, agy 1). The retained stiffness law on the isotropic
   closure removes the real mode above C = 3.277 and leaves a growing oscillating pair up to C = 10, where the
   e-folding time of 14.6 r0/c exceeds the antipodal light time; both closures carry radial signals at sqrt(3) c;
   the mode is spherical, so a response law in place needs no relay. **Fixed**: verdict line 4 and section 3.4 state
   the light-travel bound, the three retained limits and the hypotheses; item E5 starts from the retained record.
   Advisor: holds.
2. The patch size dropped the throat lapse (agy 4, codex 1). **Fixed**: light covers a proper arc of 0.50 r0 in one
   slope-closure e-folding and 0.80 r0 in an isotropic one. Advisor: holds.
3. The trade law named no measure and overreached its domain (codex 2, agy 5). **Fixed**: the product is stated for
   the two-sided coordinate-volume integral at omega with flare-out; the floor is an unattained infimum; on
   0 < omega < 1 the ledger integral runs over the continuation past r_max, and the cut at r_max keeps
   (1 + omega)^2/(8 pi); both closures are ill-posed at omega = -3/2. Advisor: holds.
4. The direction of the trade depends on the measure (codex, agy 5). **Fixed**: the proper-volume factor
   F(omega) = 2 sqrt(omega) arcsin(1/sqrt(omega + 1)) raises the floor to 1/(2 pi); the affine integral along a
   radial ray is -A(omega) c^4/(2 pi G r0), falls as 1/r0, and reproduces the retained 4 pi/(9 sqrt(3)) at
   omega = 3. In the phantom limit the throat lapse vanishes and A tends to 1 while the coordinate integral
   vanishes, which qualifies the Visser-Kar-Dadhich hypothesis, now tagged [U]. Advisor: holds; the integration by
   parts gives I_Gamma = -4 A/(kappa r0) exactly, and the proper-volume floor needed its bound stated (item 18).
5. The bulk-matter row read as a capability (codex 3). **Fixed**: the radius is a necessary condition on one stress
   component at an order-of-magnitude stress scale, and the density floor is an energy-equivalent density.
   Advisor: holds.
6. Item E6 bounded the wrong quantity (agy 2, codex 3). **Fixed in part, refuted in part**: at fixed metric a
   member raises the supplied negative energy by its energy exactly and the null-energy deficit by
   int (eps - tau_m) dV, zero at saturation, so the "at least its rest energy" bound fails for the null-energy
   budget; the deficit never falls under the null energy condition, so the sign does not reverse. The identity
   stands in section 3.3 and item E6 keeps the matched-geometry question. Advisor: holds, the remainder of
   density -4 |rho| included.
7. The member bound needs the null energy condition alone (agy 6). **Fixed**; the dominant energy condition stays
   for the lateral compression. Advisor: holds.
8. The plate model left conventions implicit (codex 4). **Fixed**: magnitudes are labeled, the allowance is the
   pair total, the 2,300 ratio refers to the graphite spacing, the universal sentence becomes the hypothesis of
   item E3, the through-plate average is marked as not integrated, and section 5 separates the measured stress from
   the mass and energy reconstruction that item E3 needs. Advisor: holds.
9. Evidence tags (agy 3, codex 5 and 7). **Fixed**: the light time 0.334 s is [X]; the ADM mass is [E]; the lapse
   reads as a deduction from the retained metric; the hand-only floor and growth time moved into `budget.json`; the
   0.335 nm row carries [U]; "exact" became "closed-form except for its growth times". Advisor: holds.
10. Record conventions (codex 6, agy 8). **Fixed**: `abs_` keys for magnitudes, the null-energy-condition key, the
    retained and unverified inputs listed in the record, the Planck length derived from the constants, growth times
    at the four digits of their retained multipliers. The regenerated record differs from the reviewed one in twelve
    growth-time values at digits five and six, in key names and in added keys. Advisor: holds, with the replay of
    item 16 owed on the committed bytes.
11. The replay pipeline reports the status of `cmp` alone (codex 6). **Refuted** for a masked failure: a failing
    generator leaves truncated output, which `cmp` rejects, so exit 0 requires byte identity. **Boundary** for
    formula coverage and mutants, which item E1 and plan step `engineering-budget-record` own. Advisor: holds.
12. The plan record (agy 7, codex 6). **Fixed**: `next_action` names the work, and one step became three, each
    closing on a named record with its tested domain or on a stop report. **Boundary**: the `scope` string stays,
    because it enters the obligation digest of every step (`obligation` in `scripts/plan_records.py`) and an edit
    would detach every existing receipt of the plan. Advisor: holds; the digest code confirms the boundary.
13. Items E1 to E7 (both reviewers). **Fixed**: E1 names three mutants and nine retained overlaps (agy counts
    fourteen; the note lists those it checked); E2 starts from the retained zero-temperature bound and leaves the
    thermal term, which exceeds the zero-temperature ideal law at gaps of several micrometers, outside its range;
    E3 takes the graphene pair as baseline with two thresholds; E4 adds the cutoff witness and the two retained
    factors; E7 adds the lattice-spacing comparison, a 5 percent tolerance and the quantity each page must match.
    Advisor: holds, with items 19 and 20.
14. Known results stated as deductions (both reviewers). **Fixed**: the tension leg is named as the Morris-Thorne
    throat tension with its one-line derivation, the optical bound cites the retained critical impact parameter
    (4/3) r0, and the plate allowance is named as the Brown-Maclay energy against E = m c^2. Advisor: holds.
15. Repeated values (codex 7). **Boundary**: each repeat carries its [E] tag or a link to the owning record, and the
    tables restate values to compare them. The live gate status in the tag definition is **fixed**. Advisor: holds.

Advisor findings on the fix commit:

16. The committed `budget.json` had met the script only in a run that regenerated the file and copied it over
    itself. **Fixed**: the six checks of the pull-request body run on the committed head, the byte replay without
    regeneration.
17. The record lacked the Advisor's verdicts, attributed every hand check to the session, and described the changed
    configuration entry as a new one. **Fixed** in this file.
18. The proper-volume floor rested on a limit. **Fixed** in b1831fbcb: with s = 1/sqrt(omega + 1) the factor
    2 arcsin(s)/(s sqrt(1 - s^2)) exceeds 2.
19. The patch limit of item E3 gives a gain of 1 by construction. **Fixed** in b1831fbcb: it is the control, and a
    perforation of period below the gap is the decisive geometry.
20. Item E4 named a Lean statement that no plan step owns. **Fixed** in b1831fbcb: the item keeps the symbolic check
    of step `engineering-budget-record`.
21. The pull-request body and the map row described the first head. **Fixed**: the map row in b1831fbcb, the body
    rewritten for the final head.

Conjectures from the reports:

- Adopted after the checks above: the empty gap window between the atomic-stress gap (0.30 nm) and the graphene
  mass gap (1.5e-13 m) (codex); the radius-independent throat force c^4/(2 G) and the member mass in units of
  c^2 r0/(2 G) (agy); the agreement of the atomic stress scale with the ideal law at a lattice spacing, as a
  hypothesis (agy); the 0.14 g peak static acceleration at the 0.58 light-year radius (both).
- Recorded and left out: the constant product of the density-matched rows, an elementary consequence of two power
  laws (codex); the optical radius that decreases outward from the throat on -3 < omega < -1, outside the omega = 3
  control section (agy); the helium and conformal-vacuum comparisons, which the linked exotic-source record already
  holds (agy).
