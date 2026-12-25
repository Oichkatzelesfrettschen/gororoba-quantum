# Brief: exact surreal core and the valuation law of sedenion zero divisors, gororoba-quantum pull request 1439

Read first: ~/Projects/gororoba-workspace/gororoba-infrastructure/workspace/AGENTS.md, then <worktree>/AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env), nothing of the private documents repositories, and nothing under <private export>, which is private. Run code: interpreter /usr/bin/python3. Checks: `python3 -I scripts/surreal_core.py`, `python3 -I scripts/surreal_derive.py` (about 60 s), `python3 -m pytest -q -p no:cacheprovider tests/scripts/test_surreal_core.py`. The checkout is sparse; read any other file with `git show HEAD:PATH`. Keep each computation under 5 minutes, with scratch files under <scratch>/rev or another directory outside every repository.

Material: the git worktree you start in, <worktree>; the whole change is `git diff origin/main...HEAD`.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The note's account of the surreal numbers (section "The core, from the definitions") is correct as mathematics. Support: scripts/surreal_core.py, its self-test. Falsifier: one wrong sentence or an identity the script fails.
2. D1 to D3 hold as stated and reduce to the named objects. Support: scripts/surreal_derive.py d1 to d3 and the proofs in the note. Falsifier: a counterexample, or a step of the proof of D3 that needs a hypothesis the note omits.
3. D4 theorem: the coordinate valuation vectors of sedenion zero divisors over a real-closed field with a convex valuation are exactly those with T1 and T2. Support: the proof in the note, d4, and the Lean theorem named there. Falsifier: a zero divisor violating T1 or T2, or a vector satisfying both that no zero divisor realizes.
4. Corollary 2: from level 5 on every pair of half valuations other than (inf, inf) occurs. Corollary 3: in a vanishing product of nonzero sedenions the four halves are pure, pairwise orthogonal, with equal norms in each factor, and these conditions are not sufficient. Support: the proofs in the note and d5. Falsifier: a vanishing product with two halves not orthogonal, or an error in the proof.
5. The two necessary conditions listed under "Open" for level 5 are necessary and are not sufficient, with the stated example. Falsifier: a direct computation.
6. Each control in scripts/surreal_derive.py and tests/scripts/test_surreal_core.py can fail for the reason it names. Falsifier: a mutation of the checked code that every control passes.
7. Each sentence with a citation says what the cited work says: Moreno arXiv q-alg/9710013 (Corollaries 1.9, 2.12), Biss, Dugger and Isaksen arXiv math/0511691 (Proposition 12.1), Koebisu arXiv 2512.13002 (Theorem 3.7), Jell, Scheiderer and Yu arXiv 1810.05132 (Theorem 6.2), Bläser 2013 (Definition 6.1), Einsiedler, Kapranov and Lind arXiv math/0408311. Falsifier: the opened page.

## Questions to answer

- Does any sentence of the note overstate a check (a finite sample called a proof, a search called priority)?
- Is there a published statement that already contains D4 or its corollaries? Name it with the theorem number.
- Do the counts in the verdict table add up to the row counts in its first column and to 1,122?
- Conjecture where nothing is posited: a further necessary condition on valuation vectors of zero divisors of level 5, with its falsifier and cheapest test.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, or hypothesis. A finding without evidence carries no weight. Say explicitly for each claim whether it survives. Print the report as your answer, under 150 lines. End with a last line `VERDICT: proceed` or `VERDICT: fix first`.
