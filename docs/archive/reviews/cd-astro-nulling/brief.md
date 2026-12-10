# Brief: gororoba-quantum PR 1211, record cd-astro-nulling (exact zero-divisor and kernel-nuller limits)

Read first: the workspace AGENTS.md, then the sections "Comments, commits and pull-request detail" and "Reviews and merges
detail" of workspace/reference.md in gororoba-infrastructure, then AGENTS.md and ci/AGENTS.md. Work read-only: change no file
except your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents.
You may run git and read files. Run no Python, pytest or build on this machine (the owner forbids batches here);
reason from the code and the retained JSON, and mark any figure you could not recompute as unverified.

Material: worktree the repository root on branch cd-astro-nulling-limits; read the change with
`git -C the repository root diff origin/main...HEAD` and the files under docs/evidence/cd-astro-nulling/, scripts/cd_astro_nulling.py,
tests/test_cd_astro_nulling.py, and the ci/gates.json and tests/test_cli_*.py edits.

## Claims under review (each a claim; justify or falsify it)

1. Sedenion criterion: a = (p, q) (octonion halves, cd_core doubling) has left-multiplication nullity 4 exactly when
   Re p = Re q = 0, |p|^2 = |q|^2, <p, q> = 0, and 0 otherwise. Status: computed (exact). Support: result.json and the
   producer. Falsifier: an element meeting the four conditions with nullity other than 4, or a non-zero-divisor
   meeting them; also check whether the producer's tests can distinguish "nullity 4" from "nullity > 0".
2. A strictly positive vector is never a sedenion zero divisor. Status: computed (300 vectors) plus a one-line
   deduction from claim 1. Falsifier: a positive zero divisor.
3. Octonion identity L_a^T L_a = (a.a) I, hence a per-pixel octonion product leaves a chi-squared detection image
   unchanged up to |a|^2. Status: proved by symbolic expansion. Falsifier: a nonzero residual entry, or a detection
   statistic in common use that is not orthogonally invariant and so escapes the argument (state which).
4. Kernel-nuller definitions and counts: dark row, kernel (quadratic phase terms cancel), live kernel (nonzero
   response), and the six counts (textbook 4-input 6/3/3, pairwise 4/0/0, real L(e1+e10) 8/2/0, complex two-term
   0/0/0, real four-term 3/0/0, complex four-term 14/7/4). Status: computed (exact). Falsifier: a definition that
   departs from Martinache and Ireland 2018 (A&A 619, A87) in a way that changes a count, or a count that the code
   does not compute as described.
5. Exhaustive XOR-closed four-term search: 79,360 operands, histogram 0:70120 1:2184 2:3780 3:672 4:1512 5:336 6:756,
   maximum 6; throughput maximum 1/4 among live operands; general samples (retained Mersenne Twister sample and the
   QRNG sample) as the record states. Status: computed (exact). Falsifier: an enumeration that misses or double
   counts operands, a global phase or symmetry that the search treats inconsistently, or a throughput formula that
   is not what a passive device delivers.
6. Closure-phase ceiling (N-1)(N-2)/2 reached by the fixed integer generic construction at N = 4, 5, 6, 8, 12, 32.
   Status: computed. Falsifier: a construction that is not passive or not generic enough to support the ceiling claim.
7. Conclusion: no four-term Cayley-Dickson operand beats the textbook 4-input kernel-nuller per input on live kernels
   (max 0.19 vs 0.75) or throughput (max 1/4 vs 3/4). Falsifier: a comparison that is unfair in either direction
   (output count, normalization, bright-output handling).
8. Record hygiene: --check byte-compares, --self-test mutations each fail as intended, predictions were recorded
   before runs as predictions.md states, the deviation (float relative-threshold bug) is disclosed, no host name,
   local path or account identifier in tracked text, citations as stated (one corrected label, one overlap note).

## Questions to answer
- Defects in code, claims and records, with file:line, ranked by consequence.
- Whether the gate layout (group 09) and the test rows follow ci/AGENTS.md.
- Conjectures the data suggest (for example a closed form for the XOR-closed histogram, or why live kernels cap at 6
  for four terms), each with its falsifier and cheapest test.

Report ranked by consequence, each finding tied to a file:line or a quoted value and marked proved, computed (with the
command you would run), or hypothesis. Print it as your answer, under 150 lines.
