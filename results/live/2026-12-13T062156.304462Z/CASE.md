# Kingston prefix transfer

One new default Open Plan job tests the two parity classifiers under simultaneous
Kingston errors. Aer cannot reproduce the actual concurrent errors or drift.
Use the first 512 words in stored register order for the primary comparison.
The full 8,192 shots preserve the historical health and baseline measurements.
The question concerns a prefix in a long acquisition. A standalone short job
can have different behavior.

## Exposure and controls

The [clean plan](record.json) at 23a955a69 places 17 replicas on 68 qubits.
The retained group reproduces the [original compiler and simulator seed identifiers](../2026-12-12T184146.637291Z/case_meta.json)
to hold those inputs fixed. Hardware supplies fresh outcomes. The current
plan uses Aer 0.18.4 with three threads in auto mode. The earlier case uses
a different simulator policy and its approval applies only to that case.

Allow adaptive disjoint placement under the [guard](../../../scripts/gram_transfer_check.py)
at half the best score with at least eight replicas. Exclude 0 through 4 and 16.
Use one static job, 32 science circuits, two assignment circuits and one isolated
misaligned control. At 20 microseconds delay and 8,192 shots per circuit,
2 s plus the shot count times the sum of delays and gate bounds gives
8.440288256 s. Expect 12 seconds. Cap the job and total at 20 seconds each.
Reserve another 20 of the 358 seconds available at planning. Require the
fresh wrapper checks, matching policy and source digest, one candidate
seed and three joint candidates. Keep the execution calibration.

## Decision

1. Apply [transfer rules 1 and 2](../2026-12-12T184146.637291Z/CASE.md)
   unchanged to the complete acquisition, including the wire contrast, first
   moment, valid fraction, replica zero and isolation checks. Missing records
   or failed health void the primary comparison. Report all exclusions and
   all-placement results. Preserve the raw data and charges.
2. On every eligible site and each of the sixteen patterns, compute the
   [three scores](../../../docs/evidence/gram-register/README.md) on the first
   512 second-moment words. A single tie or wrong sign for agreement or vote
   refutes joint success. Report original failures separately. Retain the full
   exposure transfer decision as a comparator. Report the remaining disjoint
   batches descriptively. Any primary failure keeps the long exposure as the
   reference. Success qualifies an independent short-job study only.
3. At full exposure predict strictly positive aligned means for masks 5 and 9,
   equally weighting eligible sites and patterns. Report both classes, each
   placement and assignment controls. Either nonpositive mean refutes this
   secondary prediction. Report the packed minus isolated spectrum at placement
   zero. The design leaves the aligned packing comparison and interior phases open.
4. Use one wrapper attempt after explicit approval and review. Stop on any
   failed gate or uncertain send. Preserve recovery records. Never resubmit.

The [case contract](case_meta.json) records the approval separately.

## Owner approval

> Approve one guarded Kingston attempt after review and merge. Stop on any failed gate or uncertain send. This tests fresh prefix transfer.
