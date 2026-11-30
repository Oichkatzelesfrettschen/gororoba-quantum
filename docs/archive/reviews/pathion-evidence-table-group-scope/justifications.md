# Justifications: PR 1101 review findings

Reviewer: agy Neon low, at head 3cf7eb530 (brief and report beside this file). Each finding is checked against the source, and the Advisor reviews last.

1. **The pivots heading says "without collected results" over collected runs.** Valid. Fixed: the heading reads "Pathion directories under `results/live` that the table excludes:", and `ibm_selection`'s docstring matches.
2. **`is_table_run` admits multi-group runs that `find_group` rejects.** Valid. Fixed: a table run holds exactly one group with a table family, and the test asserts that two table groups are rejected.
3. **An empty group list writes "()".** Valid. Fixed: the reason names every group, or "no group".
4. **A future ideal within 1e-15 of a 12-decimal midpoint could still flip.** Boundary.
   - The closest current ideal sits 5.2e-15 from a midpoint, about 70 times the measured drift.
   - A flip changes one CSV cell and fails `core-pathion-evidence-table`, so it surfaces as a red gate rather than a silent change. The PR records this as residual risk.
5. **Parsers for the later families.** Not in scope. The reviewer's cost-benefit agrees: only pivot a would gain rows.
