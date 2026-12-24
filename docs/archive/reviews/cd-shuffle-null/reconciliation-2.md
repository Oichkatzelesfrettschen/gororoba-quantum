# Reconciliation: second-round reads of the resolved head (T3 readers grok and Muse)

The owner chose grok and Muse. Grok read the resolved head (report in the ignored review directory). Muse was not run: opencode/muse-ember-1.1-free refused with "provider.free-limit: Free usage limit reached" (attempt log, 2026-12-22T03:15:35Z).

| Finding | Reader | Disposition |
|---|---|---|
| AMENDMENT-T4-full.md line 3 says the pilot's pooled fraction over 8 cores has sd 0.10 whatever the unit count; with one reversed maximum and n exchangeable unit maxima the count below it is uniform on 0..n, so the sd is sqrt((n+2)/(96 n)): 0.125 at the pilot's 4 units, 0.108 at 16 | grok | survives as an erratum: 0.10 is the limit as n grows, and the pilot's band of +-0.15 is 1.2 sd, not 1.5. The amendment stays as recorded (it is a prediction record); ERRATUM-T4-full.md carries the correction. The amended design's statistic is unchanged: k_c uniform on 0..4 gives Var(k_c/4) = 0.125 and sd 0.047 over 56 cores, which grok recomputed |
| reconciliation.md line 13 quotes the CD_MODE comment as P < 2^k (255 at 140 bins), but the comment states 1 <= P < 128 | grok | survives: line 13 corrected |
| Claims 1, 3, 4, 5 (the k_c variance, the half-bin refusal at 128 to 255, the 1/128 and 0.0625 arithmetic, the failed signed prediction staying failed) | grok | hold, recomputed by the reader |
| Substitute reader for Muse on head a30584559 (T6, T6b to T6d, erratum; brief claims 1 to 7) | opencode nemotron-3.5-lightning-free (the Zen free rows before it refused with provider.free-limit) | all seven claims hold, with no further defect. Commit 0793ece27 came after this read: it maps the T6 statements to gororoba-math theorems, and the parent checked each cited declaration's name and line against the Lean source (rg) |
| Input margins of neighboring cores overlap (80 columns, 24 rows), which the amendment does not discuss | grok | boundary: the score windows are disjoint tiles and the reader judges the maxima close to independent; the k_c statistic treats cores as independent, so a dependence would widen the 56-core sd. The result record reports the between-core correlation of k_c |
