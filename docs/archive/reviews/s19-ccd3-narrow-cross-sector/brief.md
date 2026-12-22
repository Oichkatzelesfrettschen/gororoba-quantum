First read ~/Projects/gororoba-workspace/AGENTS.md (the workspace guide).

Adversarial read of gororoba-quantum PR 1364, branch tess/s19-ccd3-narrow-cross-sector-result in a local worktree (diff in in a local worktree). Change no file, start no job, run no GPU or network command, spawn no subagent. Findings only, each with file:line, the claim it breaks and the evidence; under 700 words.

Targets: docs/evidence/tess-tglc-star-model/blind-s19-ccd3-cross-sector-results.md, blind-s19-ccd3/cross-sector/narrow/*, the README paragraph; read against PREDICTIONS-blind-s19-ccd3-cross-sector.md (the pre-registered record) and blind_s19_ccd3_cross_score.py (score_cmd, inject_cmd, null_merge_cmd, POWER).

Claims and falsifiers:
1. Every number in the results file matches the retained files (score.json, meta.json, null-maxima.tsv, injections-*.tsv). Falsifier: any mismatch (J, p, member, S59, S73, null 95th percentiles, null quantiles 5.095/5.769/4.17/6.75, rejected 4 of 1,004, recovery counts 0/0/1 at p 0.01 and 0/0/0 at 0.001, injected J medians and ranges).
2. Each verdict follows the record's text: J-2 holds at p 0.985; J-1 and J-3 fail; the discovery standard is not met; "bounds nothing at or below 0.91 e/s" follows from the Bound item. Falsifier: a verdict the record's wording does not support, or a missed pre-registered item (for example the null-exclusion fraction report beside J-3).
3. The explanation (trials factor; observed J equals the typical 0.91 e/s injected J) is stated no more strongly than the numbers allow. Falsifier: an overclaim or a missed alternative (for example injections scored differently from the data, or the near-member window).
4. Merging two chunk shards by the larger maximum per realization reproduces the single-pass null. Falsifier: a statistic whose merge by maximum is wrong (for example normalization statistics computed per shard), or a data maximum chosen inconsistently.
5. The strict-JSON rewrite of score.json and meta.json loses no information other than the non-finite markers. Falsifier: a changed finite value or key.
