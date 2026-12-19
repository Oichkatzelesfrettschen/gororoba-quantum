# Review brief: gororoba-quantum, branch wheel-algebra/elimination-kinds, head 3a29d14e3

Read `AGENTS.md` and `gororoba_quantum/AGENTS.md` first. Change no file; report in your reply only. Spawn no agents.

Scope: `git diff origin/main...HEAD -- gororoba_quantum/wheel_algebra.py` (one file, docstring and self-test).
Use the retained Carlstrom note `docs/notes/wheels-carlstrom.md` for the axiom numbering.

## Claims under review, each with its falsifier

1. For every square rational matrix and every right side, `solve` returns all finite components exactly when every
   leading principal minor is nonzero (then equal to the unique solution), and no finite component otherwise.
   Mechanism claimed: the non-finite elements (x, 0) absorb + and *, since both take second coordinate y y', and the
   involution leaves the finite set only at 0. Falsifier: a matrix and right side with one finite and one non-finite
   component, or all finite with a zero leading minor; or a gap in the absorption argument (for example a code path in
   `Wheel.__add__`, `__mul__`, `__neg__` or `inv` that maps a non-finite operand to a finite result).
2. On symmetric PSD G the first zero pivot's Schur row and column are already zero (|s_kj|^2 <= s_kk s_jj). With
   first zero pivot k < n - 1 every component is bottom whatever b is; with k = n - 1, b in col(G) gives all bottom and
   b outside col(G) gives last component infinity and no finite component. Falsifier: a PSD system that breaks any of
   these; a case where the docstring's sentence "infinity appears only from an inconsistent right side whose last pivot
   is the only zero one" is false on PSD input.
3. The docstring's counterexamples and fixtures return what it says: [[1,2],[2,1]] -> [1/3, 1/3];
   [[0,1],[1,0]] -> [bottom, bottom]; [[1,0],[0,0]], [1,1] -> [bottom, infinity]; float columns c3 = c1 + c2 with
   rounding -> finite; exact copy or zero column -> bottom.
4. `kind_theorem_failures` computes its expectation without the wheel and would reject a wrong `solve`.
   Falsifier: a branch that reads the wheel's output to form the expectation; a PSD test that is wrong (principal vs
   leading minors); a consistency test that is wrong; a mutant `solve` the check would pass (name one and show it).
   Known boundary: the check asserts only "last component infinity, no finite" in the inconsistent last-pivot case,
   so a wheel with infinity + infinity = infinity passes this check (the axiom and x - x tests reject it).
5. The self-test follows the repository rules: CPU-bound independent items through `parallel.ordered_map`, no new
   random seed literal, ruff/mypy clean, docstring prose accurate to the code.

Report each finding with file:line, the claim it breaks, and a concrete reproducing input where one exists. Mark each
item confirmed, plausible, or refuted by you. Say "no finding" for a claim you checked and found holding.
