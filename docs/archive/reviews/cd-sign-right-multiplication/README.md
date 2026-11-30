# Review of the right-multiplication columns and the right kernel map

The change adds statement S4 of [the sign-table Pauli structure](../../../evidence/cd-sign-pauli-structure/README.md)
with `right_columns.py` and `right-columns.json`, the right kernel map routing comparison
(`scripts/right_kernel_map_routing.py`, [its predictions](../../../evidence/annihilator-geometry/right-map-predictions.md)
and `right-map-routing.json`), a paragraph of [the annihilator-geometry program](../../../design/annihilator-geometry-program.md)
and three gates (pull request 1103).

The owner's question on local reviewers went unanswered for two hours and named no default, so no command-line reviewer
or red-teamer ran; the question stays open, and a later selection runs on the head this record names. The Advisor read
head 5ac43dcf0 with the diff and the hosted checks of 9d83d4edb. Its findings are fixed in 32b607a71.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| Hosted checks of 9d83d4edb: `test_every_replayed_record_is_declared_bound_float_free_or_exempt` failed, since `right-map-routing.json` held float half-sums | fixed in 5ac43dcf0: each half-sum is checked integral and stored as an integer; the CZ counts are unchanged. The local suite had omitted `tests/ci`; with it, 1807 passed |
| Advisor: S4 stated 2^k - 1 columns of degree k, which totals 2^(n-1) + 3 columns, not 2^n - 1; the recursion and the retained histogram give 2^(k+1) - 1 (n = 5: 9, 7, 15) | fixed in 32b607a71: the README states 2^(k+1) - 1, `validate` asserts the histogram at n = 3 to 8, and control 5 requires the old count to fail |
| Advisor: the predictions of fb8686675 cover the routing producer only | stated in the pull-request body: `right_columns.py` checks a proved statement and had no written prediction |
| Advisor: whether the S4 heading overstates the finite count | no change: the section separates the proved recursion from the count that rests on S1 |

## Open

- The local reviewer selection for this pull request.
- One seed and one optimization level fix the routed counts; a seed sweep is open.
