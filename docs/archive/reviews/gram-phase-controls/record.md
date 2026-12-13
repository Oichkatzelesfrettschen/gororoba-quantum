# Gram exposure and phase review

The T3 review covers hard numerics, a hardware plan and the replay gate
at cce1fd833. Acting review checks the source, raw joins and tests.
Neon high, Muse Ember 1.1 and Vibe GLM 5.3 Flash receive one static brief
with both programs, tests, the guard, results and case. Their read excludes
the large raw archives and imported dependencies.

## Decisions

- Neon and Muse challenge the planned-view branch. The [wrapper](../../../../scripts/approved_run.sh)
  checks a bare plan before submission, then requires the same command on
  the fresh send view. The [runner](../../../../gororoba_quantum/live_run.py)
  sets pre_send_check_command before that check. The bare plan cannot send.
  The guard now rejects missing submission metadata in the second view.
- All three challenge the budget. The policy and job envelope already match
  the retained plan. Explicit one-job and per-job limits, admission, finite
  scores and backend width checks now reject malformed references too.
  The read-only Kingston Target reports 156 wires and 4 ns per tick.
  The factor 1.36 screens a gate-time estimate with margin. The 12 seconds
  remain an expectation. The job cap controls the requested budget.
  The half-best comparison uses admitted placements. The 17 placements
  describe one plan. The approval allows adaptive placement.
- All three request stronger joins. The [reader](../../../../gororoba_quantum/gram_archive.py)
  checks the isolated replica against site zero and each ordered register.
  The analysis now checks shapes, bounds, reference identity and transfer
  validity. Site equality leaves routing differences possible.
  The synthetic control isolates prefix, later batch and excluded placement.
- Muse raises selection bias. Assignment and first moments come from other
  circuits. The isolated gap uses the full second moment and can void the
  whole job. Report all sites and the eligible subset. The test remains
  conditional on health. GLM observes identical ideal laws within a class.
  The classifier predicts the binary class of each labeled circuit.
  It cannot identify a pattern within a class.
- Neon requests separate recurrence counts, an explicit Walsh ratio and
  the scale of the contrast. The [analysis](../../../evidence/gram-phase-controls/README.md)
  gives all three. All readers question repeated-tile independence.
  The symmetric model estimates sensitivity only. Dependence can move
  rejection rates in either direction.
- The runner-image test rejects unbound floating-point probabilities.
  Integer mass bounds replace the initial SciPy table. Check the small
  six-switch tail by direct counting and compare the full table with the
  original binomial calculation. The circuit tests certify word probabilities
  at the sampled angles. They leave gate implementation on hardware open.

## Seed provenance

The runtime ledger rejects the initial plan at 45f09b59f. The earlier
completed transfer already consumes the two identifiers. The first plan
stops before submission. The [corrected case](../../../../results/live/2026-12-13T063559.299454Z/CASE.md)
uses its own ANU draw at 31253f0a0. The two plans have identical experiment
digests, policy apart from the seed references, compiled QPY digests,
placement count and estimated duration. The planning guard and 15 guard
tests pass. The runtime check accounts for all 123 retained references.
The independent readers and hosted request cover the earlier plan. The
new allocation receives the separate planning and provenance checks.

Neon high also reviews the independent allocation at 5793ebc6c and
confirms the one-job scope, matching budget, separate approval boundary
and seed indices. Hosted Codex flags the serial sign grid at 45f09b59f.
The nine independent evaluations now use the ordered process pool.
One and three workers both reproduce the checked-in result byte for byte.
