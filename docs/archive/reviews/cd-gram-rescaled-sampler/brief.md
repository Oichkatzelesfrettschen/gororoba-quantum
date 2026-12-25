# Adversarial review brief: the Chebyshev-rescaled path sampler

Read first: the workspace guide (`AGENTS.md` above the primary checkout), then this repository's `AGENTS.md`. Reviewed
branch: `cd/gram-rescaled-sampler` (`git diff origin/main...HEAD`). You may run `--self-test` (about 2 s), the test file,
and pieces of the producer on single supports; `--check` takes about 26 minutes on four workers.

Try to falsify each claim; give file, line, the claim and the evidence that breaks it.
1. The estimator is the one the exploratory script (gororoba-infrastructure docs/reviews/cd-gram-moment-followup-2026-12-23/
   worker-b/item3_norm.py.txt, the "Chebyshev rescaling" block) defines, up to h taken from the exact bracket; name any
   difference in the expansion, the letter weights, N or the truncation rule.
2. R0: every word is a product of signed permutation matrices, so X^2 <= N^2; the README claims no wider consequence.
3. The weighted block route computes q_i exactly; the self-test identities (the full sum equals the moment, block route equals
   enumeration) can fail; find a wrong producer that passes the self-test, the tests and validate.
4. Every README number equals or bounds outward what result.json gives, and the monomial values match the cited records.
5. The Pauli-grouped boundary and the scope of "best estimator" are stated no wider than the evidence.

Output: a Markdown report, findings by severity with evidence, then the claims you could not falsify.
