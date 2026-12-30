# The types lane passes under mypy 2.4.1 and 2.5.0

Tier T2. mypy 2.5.0 reports 95 errors in 37 of 1948 files that 2.4.1
passes. 24 files gain annotations or a small rewrite; 13 modules bound by
sha256 in retained records keep their bytes, and `pyproject.toml` lists
the codes 2.5.0 reports in each (21 errors).

## First independent pass

Gemini Helium medium reads 44ed75801 on six claims. It runs mypy 2.5.0 without
the overrides and finds 32 errors in 16 files, each file with exactly its
listed codes.

| Finding | Disposition |
|---|---|
| Three of the 16 listed modules are cited by receipts of open plans alone | Fixed. Those receipts state bytes observed at an earlier commit, so the three files are repaired and leave the list. |
| The comment in `pyproject.toml` names fewer causes than the listed errors have | Fixed. |
| `verify_source_closure_v2.py` takes `dict[str, object]`, and `iqm_garnet_followup.py` its own alias `Arm` | Fixed. |
| Two tests change the type of a value that compares equal | No change. The compared values are equal. |

## Second independent pass

Iceman contributor (OpenCode) reads the same head.

| Finding | Disposition |
|---|---|
| Six modules list other codes than mypy 2.5.0 reports, among 839 errors | Refuted. Its interpreter lacked the packages of the pinned environment; two runs with them read 32 errors in 16 files with matching codes. |

Mistral 5 Flash (vibe, thinking max) reads 9145cadc6, the resolved head.
It runs neither mypy nor pytest.

| Finding | Disposition |
|---|---|
| The claim "no changed file is bound by sha256" is false for the three files cited by open plans | Accepted for the wording; the pull request names them. `scripts/plan_tracker.py check` passes with and without `--base`. |
| Five values typed `dict[str, Any]` might take `dict[str, object]` | No change. Measured under both versions, `object` fails in `ghost_event_scale.py`, `test_spectra_record_types.py` and `test_a5_monomial_certificate_qi.py`; the two values of `wheel_zero_divisors.py` are indexed by the code after them. |
| Rounded rows become Python floats in `test_ascella_compilation_design.py` | No change. The test compares the size of a set of finite values. |

## Checks

- `sh ci/pr_checks.sh types` under both versions: no issue in 1948 files.
- `sh ci/pr_checks.sh lint`: clean.
- 19 test files that hold or import a changed module, on 2c4aed329 without
  the audit marker: 409 passed, 3 skipped, 1 expected failure.
- `test_builder_regenerates_the_retained_case`, an audit test, fails on
  `main` and on 44ed75801 with the same message.

## Advisor

The Advisor reads 2c4aed329 and names two gaps, both closed above: no test
had run after the three repairs, and one `object` disposition was not
measured.
