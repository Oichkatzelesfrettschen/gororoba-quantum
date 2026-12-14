# Gauge case tariff reconciliation

The T3 review covers the two Belenos documentation files at `501d55045`.
The fixed brief supplies the diff, one job counter increment in each
window, total recorded shots, the iteration cap, the billing formula
and the observed zero deltas. A later settlement or a correction to
the largest iteration cap would change the comparison.

The acting check binds both raw results through `qd_records.read_run`.
The first collection and second submission have the same counter
totals. The two cases use 34,000 and 42,000 shots. Both totals lie
below the largest per-iteration cap. The projected costs sum to 2.076.
The ceiling reserve of 2.200 includes those costs.

Neon flags an ambiguity between the iteration limit and total physical
shots. The runbook now names the iteration limit and the resulting
billing cap separately. Vibe checks both tariff calculations. Muse
identifies the conflict with the positive deltas in the historical
sample. The dated samples remain separate. The evidence supports
unresolved settlement. A zero delta supplies no guarantee of free
operation or remaining budget.

The link checker and its self-test, the plan tracker and the scoped
whitespace check pass. The receipt identifiers support the comparison
without publishing private account totals. The tests use retained
responses and require no new job.

Savant flags the scope of the positive-delta observation. The historical
sample excludes the two gauge cases. The counter increment identifies
the usage window. The difference of summed credits measures the reported
delta. Delayed reporting remains a hypothesis.
