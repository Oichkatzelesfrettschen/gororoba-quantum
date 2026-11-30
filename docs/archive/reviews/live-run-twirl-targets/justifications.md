# Justifications: agy Neon low red team of PR 1105 (head 68e9b4675)

Each finding, checked against the source, with its outcome.

1. **No cross-job placement binding (claim 6 falsified).** Confirmed: `scripts/approved_run.sh` compares a fresh plan only
   with the dry run it made seconds before, and `scripts/pathion_kernel_map_check.py` binds no qubits or archive.
   Fixed in 2c15b9a18: `results/live/2026-11-30T074018.802086Z/same_placement.py` refuses, before the send, a plan whose
   replicas, per-member cz counts or compiled archive differ from the reference plan. Controls: the five dry runs are
   admitted (exit 0); the PR 1088 decoupling run (same qubits, permuted replicas, other routing) is refused (exit 1).
   The check then caught a real recalibration: a fresh job-1 dry run at 18:59Z routed pair B and the real twins with
   155 cz against 147 on the same qubits, so the case was re-planned on five fresh dry runs (d44fc34fc) before any send.
2. **No drift control; rule 3 has an unclassified outcome.** Confirmed. Fixed in 2c15b9a18 and d44fc34fc: job 6 repeats
   job 2 last, job 4 runs directly after job 2, and rule 3 now classifies a partial reduction and a rise. The drift gate
   applies only to branches whose interval excludes 0 (Advisor), so a null difference stays decidable.
3. **Claims 1 to 3 and 5 hold.** Accepted. The test gap on the approval comparison is fixed in 0b4ceccd3:
   `test_approval_separates_twirl_targets` compares the three twirled dry runs pairwise through
   `live_run.approved_record_mismatches` (9 cases, policy differs exactly when the targets differ).
4. **precheck.py omits rep_delay.** Boundary: `prepare()` builds the per-circuit decoupling schedule from the ISA circuits
   and the Target, which rep_delay does not enter; `retain_submitted_program.py` calls it the same way.
5. **Branch base lacks the readout script.** Fixed by the merge of main (dd767f5a1), which brought PR 1100's
   `scripts/pathion_complex_map_coherent_record.py`.

Outcome: the owner approved the case to run once these were resolved; the six jobs ran on 2026-11-30 (CASE.md, "Result").
