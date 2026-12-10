# Review of the Cataldo research-state claims

The change adds nine claims (ids beginning `cataldo-`) to [docs/state/research_state.json](../../../state/research_state.json).
Its tier, read by `workspace/review_tier.py`, is T2 (292 lines of structured data). The standing pair read one brief on head
c27eec668: `codex` (gpt-6.2-sol, medium, read-only sandbox, connected apps and plugins off) as reviewer and `agy`
(`gemini-4-neon-medium`) as adversarial reviewer, both limited to reading. Both left the tree unchanged. The brief named five
claims with falsifiers: values match their records, statements stay within their evidence class, gate roles follow the
registry, coverage of gated and ungated records, and admissibility of the Lean citation.

## Findings and dispositions

Fourteen findings, eight from codex and six from agy; four pairs share their decisive source, so ten are distinct. Each
was checked against the cited file before the repair. All ten are **fixed**.

1. The exotic-source scattering ran on the omega = 1 (Ellis) throat, not omega = 3 (codex 1, agy 1;
   `prediction.md` P5, `scripts/cataldo_exotic_source_bounds.py` docstring). Fixed in the statement and the assumption;
   the 6.5e-21 shortfall is named as the 4He value.
2. The scalar slope 2.004 belongs to k r0 = 0.01 to 0.02; the retained 2.000 to 0.001 to 0.002 (codex 1, agy 3; README
   outcome table). Fixed: both slopes with their intervals.
3. The higher partial waves l = 1, 2, 3 use the Maxwell potential of the omega = 1 throat (agy 2;
   `scripts/cataldo_throat_hypotheses.py` docstring). Fixed.
4. The MMP charge scales with g_D and the mass is per mouth; the flavor count rests on the stated thermal history
   (codex 2; `_mmp` in the producer, reconciliation note). Fixed: g_D = N_D = 1, q = 3.49e19 g_D, mass per mouth, the
   thermal-history condition in the boundary.
5. The matched coefficient is 4/J^2 = 0.2048944 and the 1e-9 belongs to the quadrature of J (codex 2). Fixed.
6. The missed free fit is the first addendum's; addendum 2 is the fixed-slope re-analysis; 9.7e-13 is the addendum-4
   re-analysis, and the pre-registered addendum-3 fit left 2.2e-8 (codex 2, agy 4; prediction addenda, results.json
   `corrections`). Fixed in statement and boundary.
7. The transit theorems concern the Newtonian far-zone expression with stations at the 1 g radius and omega > 1, and the
   Einstein components are orthonormal on r >= r0 > 0 (codex 3; Lean module at 3a27951af, note N7). Fixed. The
   classification itself stands: the registry's machine-checked class is Rocq-specific, and `cd-random-defect-moments`
   cites Lean the same way (both reviewers).
8. The threshold crossing is conditional on H3 and the neighborhood size; D is W/X_i at l_out = 2000; byte replay holds
   on the Zen 4 identity and the Haswell path moves 140 fields with every verdict held; the variational exclusion is
   limited to a regular real rescaling (codex 4, agy 5; `threshold-expansion.md` Status, `threshold-hypotheses.md`
   "Numeric identity", reconciliation note). Fixed.
9. The 45-digit search ran on R - (8/3) s, and 10.72 is the remainder at s = 1e-10 against the quadratic through the
   three smaller points, with the s^3 term uncounted (codex 5, agy 6; `relation.long_search`, script line 51). Fixed.
10. Codex 6 and 7 and codex 8: the Boulware T_uu and the Unruh flux are separate observables; five flavors fit clear of
    rounding and six lie within the band; the 3.70e85 ratio holds at r0 = 1e8 m and omega = 3 and scales as r0^2; and
    the leading-log conjecture is an equality of coefficients, since an asymptotic equivalence of two functions that
    both tend to one fixes no coefficient. Fixed in the catalog-extensions, metric-consequences and higher-orders
    claims.

Both reviewers found the gate roles (`replay` for `--check`, `admission` for `--self-test`) consistent with
`GATE_ROLES` and existing claims, and the coverage complete: every gated Cataldo record is claimed and the fourteen
ungated records stay unclaimed.

## Validation after the repairs

- `research_state.py --check`: exit 0, 380 claims; `--self-test`: 74 mutations rejected (CPython 3.14.7 CI interpreter,
  compute workstation).
- Registry tests: 64 passed.
