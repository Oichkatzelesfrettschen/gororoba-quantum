# Review of the pytest contracts for the exotic-source bounds (pull request 1212)

`tests/scripts/test_cataldo_exotic_source_bounds.py` adds six fast contracts for
`scripts/cataldo_exotic_source_bounds.py`, which had only its self-test and replay gates. Tier T1. `agy` on
`gemini-4-neon-low` read the test against five claims with falsifiers and confirmed the tolerances by hand: the
record's scalar and Maxwell transmissions at k r0 = 2e-3 sit 7.0e-5 and 3.1e-5 from their matched laws.

## Findings and dispositions

1. The species test checked two ratios, from which the prefactor 90/(pi^3 l_P^2) cancels. **Fixed**: the test pins
   the femtometer count to the record (3.70384e39).
2. The helium test passed on an empty isotope table. **Fixed**: it requires both isotopes.

Planted mutants (a doubled scalar curvature term, a strict inequality in the null-energy check, a prefactor of 9 for
90) each fail a test.

## Advisor

The Advisor read the round last and found that the first version of this record, appended to the exotic-source
review record, moved a file the plan receipt of step `exotic-source-bounds` binds by sha256. **Fixed**: that file
keeps its bytes, and this record stands alone with a map row in `docs/README.md`.
