# Advisor, PR 1137

- The sibling `test_qi_pathion_null_rotation_scan.py::test_the_committed_case_matches_the_build` calls
  `rs.check(CASES, operating=False)`, which skips the operating characteristics that make the rotation gate long; it
  stays, and fails today under #1120.
- The exemption text was reworded to what was verified: each 2026-11-21 run's submission.json pins the request bytes
  by sha256; prediction.json last changed on 2026-11-15 and no record pins its digest; the check passed on an AMD Zen 4
  host with AVX-512 dispatch. Binding prediction.json instead, as the rotation scan does, would need a runner-image
  rebuild of about 33 CPU-hours.
- `tests/test_cli_record_checks.py` names no null-phase-scan script, so no other gate ran this check.
- Acceptance: `ci/run_gates.py --gates core-615` at 8ff586368: 9,233 passed, 10 failed (#1119, #1120), 43 skipped in
  1,212 s; `ci/gates.json` records 1,212 s.
- Public records corrected: #1082 (the test named, the earlier blame withdrawn), #1121 and #1119.
- The merge waits for the owner, since the exemption is a new judgment.
