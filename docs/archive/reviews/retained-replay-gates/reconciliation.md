# Retained replay gate review

Main's scheduled run 52091499380 exposes two unbound numerical replays and a
mypy module-name collision. The repair compares finite floats within the
declared per-record tolerances and compares parsed object keys, array shape,
and other scalar types and values exactly. A dedicated mypy invocation covers
the IBM lifetime analyzer while the main sweep continues to cover its sibling
inventory module.

Sonnet high reads `447d37966` and reproduces the runner-record failure on the
base. Its focused replay declaration and source-partition checks pass on the
repair. The full-suite dispatch 52162315056 passes on `476abbda1`.
The free second-reader routes refuse service. The Sonnet high fallback reads
`437e350dc` and demonstrates six surviving replay-comparator mutants against
the original focused tests.

- Fixed in `f0c340d23`. The tests reject missing, extra and renamed dictionary
  keys and exercise both directions of the Boolean and integer type boundary.
- Fixed in `f0c340d23`. The tests independently require both absolute and
  relative tolerance, reject a widened tolerance and reject equal infinities.
- Fixed in `f0c340d23`. The comparison rejects a nonfinite or negative
  tolerance before comparing any values.
- The tests compare parsed JSON shapes. Key ordering, serialization whitespace
  and duplicate spellings rejected or collapsed by the JSON parser lie outside
  this comparison. Sub-tolerance changes lie within the documented absolute
  error contract. Exact identity and count fields retain their own type checks.

The acting reconciliation confirms the dispositions against both callers,
the runner ledger and the synthetic test cases. Thirteen focused tests pass.
The mutation harness rejects all six distinct mutants. Pinned Ruff and mypy
pass on both affected Python files. The exact nightly and hosted review
receipts live on the pull request.
