# Brief: field labels of the A_5 findings rows and two prior-source credits

Read first: the AGENTS.md at the root of the current directory, then docs/evidence/a5-exceptional-fibers/ledger.py (the definition of the primes column). Work read-only: change no file, start no job, spawn no subagent. Text reads, git reads, and short python3 reads of the TSV only.

Material: the worktree (the reviewed worktree) (branch a5-ledger/any-field-labels), `git diff origin/main...HEAD`: docs/evidence/a5-exceptional-fibers/ledger.tsv (71 rows, primes cell; rows A5-661 and A5-765 also the basis cell), docs/archive/reviews/a5-ledger-any-labels/{record.md,operand_kernels.py,operand-kernels.json}, docs/evidence/a5-nilpotent-idempotent-counts/README.md.

## Claims under review (each is a claim; justify or falsify it)

1. Each of the 71 new labels follows from the record's rules and from the row's own claim and basis text. Falsifier: a row whose label is wider or narrower than its evidence. Open at least fifteen rows, among them A5-033, A5-044, A5-069, A5-178, A5-218, A5-234, A5-235, A5-261, A5-317, A5-372.
2. The 23 rows that keep `any` name no coefficient field, except the three marked UNRESOLVED. Falsifier: a kept row whose claim or basis states a field. Open A5-004, A5-013, A5-038, A5-046, A5-076, A5-204, A5-453, A5-494, A5-500, A5-606.
3. The record's counts add up: 53 + 11 + 7 = 71, and 71 + 23 = 94. Falsifier: a recount from the diff and from the verdict table.
4. The kernel table equals operand-kernels.json, and operand_kernels.py checks what its docstring says. Falsifier: a cell that differs, or a wrong operand the validation accepts.
5. The credits are accurate and no wider than the sources. Quotes: Flaut and Baias, arXiv 2403.18645v2, eq. (1.), "a^2 - t(a) a + n(a) = 0" for an algebra over a field K with a scalar involution (a + conj a and a conj a in K 1); Remark 3(iv), "in an algebra A_t, if exist, we have only nilpotent elements of index two", where the section takes every delta_i = -1 over Z_p. Aristidou, Brown and Chailos, Theorem 3.1: "x is idempotent if and only if a_0 = (1+p)/2 and sum a_i^2 = (p^2-1)/4" for x in O/Z_p; Theorem 3.9: "x is nilpotent if and only if x is purely imaginary and N(x) = 0. Furthermore, if x is nilpotent, then x^2 = 0." Falsifier: a sentence of the rows or the README that these quotes do not carry.
6. "Such a table is one whose conjugation is a scalar involution" (A5-765): for a table with e_0 = 1, e_i^2 = -1 and s(i, j) = -s(j, i), the map that fixes e_0 and negates e_i reverses products and has x + conj x and x conj x in K. Falsifier: a basis pair on which it fails.

Name defects with file:line or row id, rank them by consequence, tie every claim to a file:line or a command with its output, and print the report as your answer in under 120 lines.
