# Review reconciliation: the scope of the docs type gate

Tier T3. The brief is the one the second reader received, with paths made repository-relative; it carries the
dispositions of the first reader.

## First reader: agy, Neon high, on `8b81f9e5a`

| # | Finding | Disposition |
|---|---|---|
| 1 | The scope claims coverage that 73 tracked scripts under `docs/evidence` lack | Fixed: the scope names the two directories whose scripts neither command reads, and a test counts them. |
| 2 | A script dropped from the gate and absent from the lane escapes the tests | Fixed: the gate must name every tracked evidence script outside the two directories. |
| 3 | The helpers diverge from mypy and from the shell in what they read | Fixed for the forms the lane uses; the lane reader refuses the forms it does not model. |
| 4 | The four tests accept wrong repository states | Fixed: each rule has a mutation that fails. |
| 5 | The scope sits where neither the pull-request checks nor a tool shows it | Boundary: `ci/layout-and-gates.md` documents the key; no tool prints it. |
| 6 | The test walks the manifest's raw key instead of its loader | Fixed: the test reads through `ci/manifest.py`. |

## Second reader: opencode, DeepSeek high (paid seat), on `acfc682bf`

| # | Finding | Disposition |
|---|---|---|
| 1 | mypy follows imports, so it reads scripts that neither list names | Fixed: the scope says so, and a test holds one named source that imports an unnamed sibling. |
| 2 | The scope contradicts itself for the scripts of `scratch-runs/analysis` | Fixed: the scope is written from the test's constants. |
| 3 | The no-workflow guard misses `run_gates` and `.yaml` files | Fixed. |
| 4 | The scope test checks substrings | Fixed: the scope equals `scope_text()`. |
| 5 | The lane reader accepts forms it does not model | Fixed: seven bad lanes are refused. |
| 6 | The gate test is one-directional | Fixed: a symmetric difference. |

## Hosted round: Codex, on `dc820b1ad`

No findings.

## Advisor

Read `8115d029c`. Verdict: resolved; the count of `tests/ci` in the pull-request text follows the head.

Open: `tests/ci/test_seed_provenance.py::test_retained_qrng_references_match_the_runtime_ledger` fails on main
and on this branch alike, on a ledger row this change does not touch.
