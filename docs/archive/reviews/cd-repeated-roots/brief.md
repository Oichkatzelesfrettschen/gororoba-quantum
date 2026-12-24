# Brief: gororoba-quantum 89a2e2733, zero divisors whose compressions always have a repeated root

Read first: workspace/AGENTS.md, the section "Comments, commits and pull-request detail" of workspace/reference.md, workspace/reviews.md, then AGENTS.md of the worktree. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (credential paths) and nothing of the private documents repositories. Run code and tests: interpreter "$PYTHON", with `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`; commands: `"$PYTHON" -B -W error scripts/cd_repeated_roots.py --check docs/evidence/cd-repeated-roots/result.json`, the same script with `--self-test`, and `"$PYTHON" -B -m pytest -q -p no:cacheprovider tests/scripts/test_cd_repeated_roots.py`. Keep each computation under 5 minutes and 2 threads, with scratch files in a new directory under /tmp outside every repository.

Material: the git worktree you start in, <worktree>, a detached checkout of gororoba-quantum at 89a2e2733. The whole change is `git diff origin/main...HEAD`.

## Claims under review (each is a claim, not a fact)

The record is docs/evidence/cd-repeated-roots (README.md, predictions.md, predictions-higher-nullity.md, result.json) with scripts/cd_repeated_roots.py.

1. Theorems 1 to 6 of the README are proved by the written arguments. Status: proved on paper, unchecked by a proof assistant. Falsifier: a gap, an unstated hypothesis, or a point that violates a statement.
2. No zero divisor of A_5 gives s a repeated root in every direction w. Status: proved on paper with exact orbit checks. Falsifier: a zero divisor of A_5 outside the listed orbits, or one where the leading form is not squarefree.
3. At nullity 8 of any level D_y vanishes identically exactly when the space of compressions is 0 or a line of multiples of a unitary matrix. Falsifier: a nullity-8 point on either side.
4. 8,448 of the 179,712 four-term zero divisors of A_6 have D_y = 0 (4,032 at nullity 8; 2,688, 864 and 864 at nullities 12, 16, 20 by a rank certificate). Status: computed. Falsifier: a recount, or a point that the certificate misses.
5. The finite lattice of points in the rank certificate decides the rank bound for every direction. Falsifier: a polynomial of the stated degree that vanishes on the lattice and not elsewhere.
6. Ledger rows A5-788 to A5-790 state no more than the record.

## Report

Attack each claim: try to falsify it before you accept it. For each record script compare the self-test and --check with the code, tie each README number to a key of the result file, and list the README statements that no require() covers. Name conjectures the evidence suggests and no record states, each with its falsifier and cheapest test. Rank findings by consequence. Tie every finding to a file:line, a command with its output, or a theorem name, and mark it proved, computed, measured or hypothesis. Say which claims you could not falsify and how you tried. Print the report as your answer, under 200 lines.
