# Retained nightly repair review

The T3 review tests whether parsed replay records preserve exact fields, structure,
and the declared numerical tolerance, whether both records have matching gate declarations,
and whether the type-check partition covers every previously checked source.

Neon High reads `447d37966` against `096ed7934` and returns proceed. It checks the two replay
declarations and the 656-source type partition. The callers supply finite positive tolerance
literals. The first test commit adds an explicit replay control.

The Go plan gate closes the primary second-reader route. Nemotron Lightning and Flint both
return free-limit refusals. Sonnet High reads `437e350dc` against `17be4e6e9` through the plan
allowance and returns fix first.

| Finding | Disposition |
|---|---|
| Key-set, absolute and relative tolerance, infinity, and exact-type mutants survive | The replay test checks removed, renamed, and added keys, both tolerance modes and their rejection bounds, equal infinities, and booleans in integer positions. |
| A nonfinite tolerance can admit an invalid replay | Both callers supply fixed finite positive tolerances, and the gate declarations name those same constants. This helper serves those internal replay callers. |
| A crossed replay float smaller than the absolute tolerance could lose precision | The retained Kingston record has 92 floats. Every nonzero float has magnitude at least 1e-5. The stated bound applies to the current record. |
| Byte-level formatting and duplicate keys are outside the parsed-value check | The replay contract compares parsed JSON objects from committed producer output. The producer writes a dictionary, so whitespace and key order carry no evidence. |

The acting reconciliation verifies the conflict-free base update and the two unchanged
replay declarations. The repair candidate at `476abbda1` passes all four suites in
[run 52162315056](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/actions/runs/52162315056).
A second candidate suite at `a8e7f46bb` includes the updated base. The final test additions
exercise the replay helper and leave its production behavior intact.
