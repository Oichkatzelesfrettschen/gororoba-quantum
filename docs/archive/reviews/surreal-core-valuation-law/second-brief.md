# Brief: exact surreal core and the valuation laws of zero divisors, gororoba-quantum pull request 1439, second pass

Read first: ~/Projects/gororoba-workspace/gororoba-infrastructure/workspace/AGENTS.md, then <worktree>/AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env), nothing of the private documents repositories, and nothing under <private export>, which is private. Run code: interpreter /usr/bin/python3. Checks: `python3 -I scripts/surreal_core.py`, `python3 -I scripts/surreal_derive.py` (about 10 s), `python3 -m pytest -q -p no:cacheprovider tests/scripts/test_surreal_core.py`. The checkout is sparse; read any other file with `git show HEAD:PATH`. Keep each computation under 5 minutes, with scratch files under <scratch>/rev or another directory outside every repository.

Material: the git worktree you start in, <worktree>; the whole change is `git diff origin/main...HEAD`.

## Findings so far (first reader, agy on Neon high, on head 52fc3c663; the head under review is HEAD)

| Finding | Disposition |
|---|---|
| 1 controls survive eight mutations (purity in criterion, hereditary is_number, one-sided gaps, birthday_of_form, is_real, the pencil of W, the valuation key) | Fixed: witnesses that break one condition alone, self-test lines for each function, the pencil computed from the slices of W, the order of the value group; the mutations were rerun and each now fails a control |
| 2 the definition of a number form omits that every option is a number | Fixed in the note and in surreal_core.py |
| 3 D3 needs the real border rank and R inside K | Fixed: both stated, with a tensor whose real and complex border ranks differ |
| 4 the candidate counts add to 1,119 | Fixed: 123 on algebras |
| 5 the note says the script builds 255 pairs | Fixed: 60 built before the scaling, 195 shown to admit none |
| 6 a step of the proof of Corollary 3 repeats itself | Fixed: the products (b, -a)(c, d) and (c, d)(a, b) |
| 7 Moreno states the necessity alone | Fixed: Biss, Dugger and Isaksen carry the equivalence |
| 8 no map row, serial loops, a dead statement | Fixed: docs/README.md row; the rank and kernel loops run through parallel.ordered_map; statement removed. Boundary: the pattern loop of d4, the census of d1 and the basis identity of d5 stay serial |
| conjecture: a valuation law at level 5 | Adopted as D5 with a new proof through the coassociative form and constant 4 |

The fix diff is `git diff 52fc3c663..HEAD`. Check each fixed row against it, then read the whole resolved change for what the first reader missed, D5 and its proof first. Report a resolved finding again only with new evidence.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The note's account of the surreal numbers (section "The core, from the definitions") is correct as mathematics. Support: scripts/surreal_core.py, its self-test. Falsifier: one wrong sentence or an identity the script fails.
2. D1 to D3 hold as stated and reduce to the named objects. Support: scripts/surreal_derive.py d1 to d3 and the proofs in the note. Falsifier: a counterexample, or a step of the proof of D3 that needs a hypothesis the note omits.
3. D4 theorem: the coordinate valuation vectors of sedenion zero divisors over a real-closed field with a convex valuation are exactly those with T1 and T2. Support: the proof in the note, d4, and the Lean theorem named there. Falsifier: a zero divisor violating T1 or T2, or a vector satisfying both that no zero divisor realizes.
4. D5: the level-5 law (L1), (L2), (L3) holds for every zero divisor of A_5(K), by the proof in the note; support also d5 in scripts/surreal_derive.py. Falsifier: a step of the proof that fails (the defect form and its bound by |u ^ w| |r ^ s|, the use of both equations, the three-term identity, the passage to valuations), or a level-5 zero divisor that violates a condition.
4b. Corollary 2: from level 5 on every pair of half valuations other than (inf, inf) occurs. Corollary 3: in a vanishing product of nonzero sedenions the four halves are pure, pairwise orthogonal, with equal norms in each factor, and these conditions are not sufficient. Support: the proofs in the note and d5. Falsifier: a vanishing product with two halves not orthogonal, or an error in the proof.
5. Under "Open", the residue condition alone is not sufficient, with the stated example. Falsifier: a direct computation.
6. Each control in scripts/surreal_derive.py and tests/scripts/test_surreal_core.py can fail for the reason it names. Falsifier: a mutation of the checked code that every control passes.
7. Each sentence with a citation says what the cited work says: Moreno arXiv q-alg/9710013 (Corollaries 1.9, 2.12), Biss, Dugger and Isaksen arXiv math/0511691 (Proposition 12.1), Koebisu arXiv 2512.13002 (Theorem 3.7), Jell, Scheiderer and Yu arXiv 1810.05132 (Theorem 6.2), Bläser 2013 (Definition 6.1), Einsiedler, Kapranov and Lind arXiv math/0408311. Falsifier: the opened page.

## Questions to answer

- Does any sentence of the note overstate a check (a finite sample called a proof, a search called priority)?
- Is there a published statement that already contains D4 or its corollaries? Name it with the theorem number.
- Do the counts in the verdict table add up to the row counts in its first column and to 1,122?
- Is D5 together with the residue condition sufficient at level 5? Give a vector that meets both and that no zero divisor realizes, or an argument.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a theorem name, each marked proved, computed, or hypothesis. A finding without evidence carries no weight. Say explicitly for each claim whether it survives. Print the report as your answer, under 150 lines. End with a last line `VERDICT: proceed` or `VERDICT: fix first`.
