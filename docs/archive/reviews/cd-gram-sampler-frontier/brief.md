# Adversarial review brief: the Gram path sampler below the frontier

Read first: the workspace guide (`AGENTS.md` above the primary checkout), then this repository's `AGENTS.md`. Reviewed
branch: `cd/gram-sampler-frontier` (`git diff origin/main...HEAD`). You may run `--self-test`, the test file and `--check`
(about 7 minutes on four workers) with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`.

Try to falsify each claim; give file, line, the claim and the evidence that breaks it.
1. Q0: |tr W| / 2^n <= 1 for every word of the sampler, so E[X^2] <= N_J^2 and S(eps) <= N_J^2 / eps^2; the README states no
   wider consequence than that bound gives.
2. Every verdict evaluates the rule predictions.md states, and every cell lies below x = n.
3. `moment` computes the same E[X^2] / N_J^2 as `levels.moment_combine` (the producer requires agreement) and the block route
   matches word enumeration; find a wrong producer that passes the self-test, the tests and validate.
4. Every number in the README equals or bounds outward what result.json gives.
5. The supports are the retained identifiers the README names, and no new randomness enters.

Output: a Markdown report, findings by severity with evidence, then the claims you could not falsify.
