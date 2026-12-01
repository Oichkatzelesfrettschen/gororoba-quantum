# Review record: Gram form and mixed moments of the definite twists (gororoba-quantum PR 1109, MATH-301 and MATH-302)

The owner chose grok, codex (gpt-daybreak-blue-latest, low effort) and opencode (opencode-go/glm-5.3) as reviewers and
agy gemini-4-neon-high as the red team, on one brief that covered this PR, PR 1108 and gororoba-math PR 166. All ran
read-only at head 701c18875, with MCP servers off (codex kept arxiv and zbmath); `git status` was clean after the runs.
The Advisor reviewed last.

## Findings and dispositions

1. M0 skipped e_31 as u, because the pair loop i < j never puts index 31 first, so a twist that differs only at e_31
   would pass M0 (agy). Upheld: M0 is now compared on all 31 units.
2. "M4 and M6 separate a twist on a single pair" and "the cheapest exact separating observables" overstate. A small
   twist stays inside the B_t range on every pair (agy), and the Gram traces of (e_2, e_3) already separate Q1 (grok).
   Upheld:
   - The record adds Q4 = diag(11/10) on e_2. Its outcome, recorded after the review: separated jointly, no
     single-pair witness for any moment.
   - The README limits the single-pair result to Q1 and Q2.
   - A corollary of T2 and T3 states that the Gram coefficients of one pair of units separate every non-scalar
     definite twist (grok and opencode).
3. M0 to M6 are operator traces, not circuit observables (codex, agy). Upheld: the README says so and names what a
   circuit estimate would need.
4. The module docstring dropped definiteness and the sign; an indefinite involution has an isotropic form (grok). Also,
   B_0 is excluded by definiteness (agy). Upheld: the docstring, the README, A5-729 and the map row say "definite" and
   "t != 0", and the README names the indefinite counterexample.
5. `validate` lacked requires the README relied on: Q versus Q^2 for the scalar maps, M0 at B_t, the T1 twist set
   and the T4 dimension set (grok, agy). Upheld: each is now required.
6. No control mutated the weight placement of a twist (codex). Upheld: a self-test control compares the output-coordinate
   placement with the input-coordinate one (M3 at e_2, e_3 under Q1). The synthetic separation control and the
   tampered-rank control are now described as known-bad inputs, not mechanism mutants.
7. The kernel mutant deletes more than the 31 coordinates H(31, b) (codex). Upheld in wording: the README states the
   bound 465 from those coordinates and that the mutant deletes other constants, with rank 303.
8. The README sentence on the Q and 2 B mutants read as universal (opencode). Upheld: it is scoped to the five maps.

## Leads (recorded, not checked here)

Both leads are checked in [the twist-invariant record](../../../evidence/a5-twist-invariants/README.md): each holds.

- A proof sketch that Phi has full rank at every level (agy): Phi splits into J - I and XOR blocks that are the identity
  modulo 2.
- A single-pair invariant J(e_1, e_2) built from second and fourth moments, zero exactly at B_t among definite twists
  (agy). Two restricted Gram operators of a pair (codex).

## Validation after the corrections (compute workstation, 55287eb88)

The Advisor's items, applied: the five Gram forms and the per-pair root counts map through parallel.py; the corollary
pair is recorded and required for each T1 map, with the indefinite twist qind as the control whose form is isotropic;
the M1 and M2 requires cover every twist; and predictions.md records the post-run changes with their date.


- `scripts/a5_twist_moments.py --out`, then `--check`: matches; `--self-test` and `-O --self-test`: 8 controls.
- pytest of the test module: 7 passed.
- Pinned ruff format, ruff check and mypy: clean.
- `ledger.py --check`: exit 0; `check_markdown_links.py`: 1652 files resolve.
