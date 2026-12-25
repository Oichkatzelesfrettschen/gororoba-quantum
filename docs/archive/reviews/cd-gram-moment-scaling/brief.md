# Adversarial review brief: Gram-sampler moment scaling

Read first: the workspace guide (`AGENTS.md` in the directory above the primary checkout), then this repository's
`AGENTS.md`. Reviewed branch: `cd/gram-moment-scaling`, diff `git diff origin/main...HEAD`. You may run
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B -W error scripts/cd_gram_moment_scaling.py --self-test` and
`python3 -m pytest -q tests/scripts/test_cd_gram_moment_scaling.py`; do not run `--out` or `--check` (about 30 minutes and
1 GB per worker).

Try to falsify each claim; give file, line, the claim and the evidence that breaks it.

1. Every number in `docs/evidence/cd-gram-moment-scaling/README.md` equals what `result.json` gives.
2. Each verdict in `verdicts()` evaluates the rule `predictions.md` states, and the README reports P1b as failed with the
   residual classes the record holds.
3. The second solver is independent of ARPACK, its residual is the true |A v - theta v| / |v|, and the rounding guards make the
   written fields stable across BLAS kernels.
4. The sample-count statement (log2 S, x*(n), "no measured cell in the polynomial regime") follows from the cells, and the
   README labels its extrapolation as inference.
5. The truncation statement: the coefficient-law ratios, the greedy s0 values and J = k on greedy supports match the record;
   rho* has no root at s0 >= 1/2.
6. Checks that can fail: find a wrong producer that passes the self-test, the tests and validate.
7. The review record and the seed allocation account for every finding and every draw value read.

Output: a Markdown report, findings by severity with evidence, then the claims you could not falsify.
