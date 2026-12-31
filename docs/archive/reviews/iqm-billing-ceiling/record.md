# Review record: the billing ceiling on every retained Garnet job

Subject: `check_billing_ceiling` of `scripts/iqm_measurement_sequence.py`, `docs/evidence/iqm-billing-v4/later_jobs.py`
and its record.

| Reader | Head | Finding | Disposition |
|---|---|---|---|
| agy (Gemini Helium) | f3326887f | Runs are chosen by the directory name | The `qc` of the submission chooses them |
| agy | f3326887f | The test pins the excess of v2 alone | It pins both |
| agy | f3326887f | The note names a prediction that no file holds | The sentence is removed |
| opencode (Iceman) | 418a01c0e | The start of a job id could stand for two jobs | Two jobs with one start fail the check |
| opencode (Iceman) | 418a01c0e | `prx_12` is untested in `circuit_seconds` | Refuted: `row_of` prices the circuits of three jobs that hold it, and the replay gate compares their record |
| Advisor | 418a01c0e | The test exceeds the time of an unmarked test; the record states no kernel class; the CI tests were run in part | The runs are read in parallel; the class is stated; all of `tests/ci` was run |
| agy (Gemini Neon) | a57a28606 | The runs are read in series | They pass through `parallel.ordered_map` |
| agy | a57a28606 | `later_jobs.py` stands in neither the lint nor the type list | It stands in both |
| agy | a57a28606 | The failure of v3 is never reached | A margin of 0.362 s reaches it |
| agy | a57a28606 | The main pinching run sets the largest leave-one-out residual, not each | Corrected |
| agy | a57a28606 | No test reads a passive, mock or failed run | A bounded test builds each, and an audit test reads a passive, a mock and an Emerald run of the tree |
| opencode (DeepSeek v4.1 Flash) | a57a28606 | "Every retained job" is wider than what the check reads | The texts name completed active-reset Garnet jobs |
| opencode | a57a28606 | The count is a lower bound | Kept: a later job must enter without an edit |
| Codex, hosted | 108a9cc38 | The tests of the retained runs stand outside the audit mark | Both carry it; bounded tests of the filter and of the arithmetic run on each pull request |
| Codex | 108a9cc38 | The left-out fits run in series without a stated time | The time stands beside them, 4 ms for all |

vibe (Mistral 5 Flash) ended at its time limit without a report: not run.

`later_jobs.py` reproduces its record on a processor without AVX-512.
