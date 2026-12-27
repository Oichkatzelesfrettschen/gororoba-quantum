# Adversarial review: archive note section on point tables

Read-only review of `git diff origin/main...HEAD` in this worktree. Read `AGENTS.md` here first. Change no file. Do not open the private export; the verdict counts in the first paragraph come from it, so check only their arithmetic (sum 1,636; decided = holds + published + in part + fails).

Claims, each with its refutation:
1. Every sentence of the new section with a function name is what that function computes or proves. Refuted by a sentence that says more than its check.
2. The finite probes prove what the section says: products of generators decide closure, and agreement on e_i and e_i + e_j decides a biquadratic identity. Refuted by a gap in the argument.
3. `symmetries` counts every signed coordinate permutation that preserves the set and no other. Refuted by a set where it miscounts.
4. The statements marked [T] are true: the parity identity, the cut, the dimension statement. Refuted by a counterexample.
5. The controls can fail. Refuted by a control that holds for the wrong reason.
6. The section agrees with the rest of the note, and with the tables of the sibling checkout gororoba-open (`data/csv/cayley_dickson/`). Refuted by file and line.
Report each claim as holds or fails with evidence, then other defects, most severe first.

Earlier readers reported on earlier heads and their findings are resolved. The 32-row table is `curated/01_theory_frameworks/Reverse_Mapping__Pathions_to_421_E__Lattice.csv` of gororoba-open. The tests in `cd_external/filtration.rs` are in gororoba-open PR 412, which merges before this change.
