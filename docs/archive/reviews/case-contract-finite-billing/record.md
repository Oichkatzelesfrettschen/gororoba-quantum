# Finite provider case budgets

Review of the contract and pre-flight amount checks against main at
`61c0608d7`, January 1, 2027. Tier T3: resource admission and spend.

## Reproductions and dispositions

- IBM total execution seconds, Quandela maximum credits and IQM maximum
  credits accepted positive infinity. A nonfinite IBM receipt's remaining
  time or reserve and an IQM receipt's maximum bypassed gate 4; Quantum
  Inspire accepted NaN as a queue limit. The validators now reject nonfinite
  quantities, including JSON exponent overflow, and values that cannot
  convert to a finite nonzero float when nonzero. Integers too large for
  that conversion no longer raise OverflowError.
- IQM expected seconds times price was rounded: 0.1 times 0.2 exceeded
  the ceiling 0.02, while the square of 1.0000000000000002 admitted the
  lower ceiling 1.0000000000000004. Both checkers use exact rational
  arithmetic on parsed decimal amounts (JSON literals and string
  balances; direct float inputs use their decimal representation).
  A literal duration 30.00000000000000000001 no longer equals 30.
- Negative price/queue count/reserve and a Boolean shot count passed
  gate 4 in the affected fixtures. Resource amounts are nonnegative and
  queue limits/counts integral; shots are positive integers. The case
  contract also rejects Boolean and float aliases of integer backend IDs.
- A JSON list or object as provider raised TypeError; malformed case JSON
  escaped the pre-flight verdict. Both now report failures without a
  traceback. The seed-provenance gate also fails on malformed JSON.

## Evidence and boundaries

The contract test mutations first gave 23 failures. The added pre-flight
mutations gave 12 failures of 13 cases before the pre-flight fix. After
the exact-literal check and additional controls, 247 tests pass under the
repository's Python 3.14.7 environment:

    "$PYTHON" -B -m pytest -q tests/scripts/test_check_case_contract.py tests/scripts/test_preflight_check.py tests/scripts/test_provider_job_budget.py tests/scripts/test_gram_standalone.py

Pinned Ruff format, Ruff check and mypy pass on all four touched Python
files. Tests hold the retained four-provider pre-flight fixtures and
the standalone Gram contract checks. All verdicts depend on local
records, not on a provider-side cap or a fresh live read. No approved
case, raw acquisition, provider record, credential or job changes.

Independent reader reports and the workstation admission gate are not yet
complete. Do not infer a merge decision from the local evidence alone.


## Independent local review follow-up: bind the contract to the receipt

At `a33f3e16a`, the independent reader copied the retained IQM run
`2026-11-23T162638Z-garnet-grover-plane-mirrored-101-grover` and supplied
a structurally valid contract with a 0.05 credit maximum beside its
9.5 credit receipt. All six gates and the contract admitted it. A
different provider's contract, a mismatched IQM case name, and a changed
receipt manifest digest also admitted in the first control run.

The contract verdict now checks provider identity and the available
manifest/receipt binding, then compares the actual hard limits and
relevant provider fields. It does not confuse an expected value with
a hard provider limit. The four mutants now fail; the matched contract
passes. Additional matched and narrower Quandela controls, matched
and wrong-type Quantum Inspire controls, the retained sixteen IBM
case/record pairs and an IBM per-job-ceiling mutant pass. The original
four-provider pre-flight controls remain unchanged: no receipt or
case file has been rewritten. The full touched suite above now passes
256 tests under Python 3.14.7; the pinned lint and type tools pass.

The old receipts bind their manifest but do not bind the bytes of
`case_meta.json`. The verdict checks consistency of the retained
artifacts, not the authenticity or scope of an external approval.
Independent required model seats and the hosted review remain open.
