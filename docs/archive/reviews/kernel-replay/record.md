# Kernel replay evidence

The T3 review at 0c0cafd6b tests the opt-in completion rule, evidence
integrity, false positives and bypasses against the public patch. The
acting review checks the merge-base path, strict integer typing and
the distinction between retained observations and execution evidence.
Neon Medium and free Muse supply static reports. Free Savant reaches
210 seconds without a verdict. The acting review reconciles the reports.

| Reader | Finding | Disposition |
|---|---|---|
| Neon | A newer receipt can reuse an old run. | The JSON and receipt now share the exact observation timestamp. The mutation test changes just that timestamp. Each source dependency still needs its own digest. |
| Neon and Muse | Dotted directories fail and diagnostics mention only clauses. | The path check accepts dotted names and mixed-case JSON extensions. The test uses both. Errors now name both protections. |
| Neon | Equal times use list order. | The runbook defines that tie break. Earlier entries at the same instant remain historical. The merge-base check rejects new entries inserted before prior declarations. |
| Neon and Muse | Earlier clauses and unrelated follow-ups can conflict with the fixed success summary. | The runbook restricts opt-in to compatible histories. The check names incompatible clauses. Failed runs remain open obligations. |
| Acting review and Muse | Identical hashes may describe invented data. | The gate checks the blob and reported values. Execution and reference provenance remain separate review inputs. |

The focused tracker suite passes 31 tests, including the negative controls
for nonzero statuses, bool, float, unequal hashes, missing fields, mismatched
revision bytes, negation, timestamp substitution and dropped contracts.
Existing observations remain unchanged.
