# Advisor, PR 1105 (before the first send)

- Blocking, applied: the 07:40Z reference was stale (a fresh dry run confirmed it, and the case was re-planned); the
  archive comparison is real (every fresh dry-run directory carries isa.qpy.sha256); the drift gate is scoped to
  branches whose interval excludes 0, and job 6 carries a prediction.
- Non-blocking, applied: the known-bad control exits 1 without a pipe; the submit ran from a clean checkout of the pushed
  head with the interpreter of the dry runs; job 1's billed seconds (11) were checked before the rest were sent; the
  submitted runs passed precheck.py before the readout.
- Reported to the owner: job 6 spent 11 s beyond the five-job case the owner read.
