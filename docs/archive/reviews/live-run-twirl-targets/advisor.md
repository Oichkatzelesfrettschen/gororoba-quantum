# Advisor, PR 1105 (before the first send)

- Blocking, applied: the 07:40Z reference was stale (a fresh dry run confirmed it, and the case was re-planned); the
  archive comparison is real (every fresh dry-run directory carries isa.qpy.sha256); the drift gate is scoped to
  branches whose interval excludes 0, and job 6 carries a prediction.
- Non-blocking, applied: the known-bad control exits 1 without a pipe; the submit ran from a clean checkout of the pushed
  head with the interpreter of the dry runs; job 1's billed seconds (11) were checked before the rest were sent; the
  submitted runs passed precheck.py before the readout.
- Reported to the owner: job 6 spent 11 s beyond the five-job case the owner read.

# Advisor, PR 1105 (after the run and the Codex round)

- Rule 1's "pooled standard error" was read as replica scatter after the data existed; PR 1088's case read it over
  pooled shots. Applied: the readout reports both readings, and rule 5 is undecided under the first and holds under the
  second.
- Predictions on undecided rules are "not scored", not "held". Applied in readout.py and CASE.md.
- "Gate twirling removes it" rested on an unpaired difference. Applied: the paired job 3 - job 2, job 3 - job 6 and
  job 5 - job 2 intervals are reported as exploratory; each contains 0, so the earlier wording (also in the commit
  message of 334db7b1e) is withdrawn.
- Merge order: PR 1106 first, then this branch adds change 0002 for its six runs before its own merge.
