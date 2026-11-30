# Advisor: PR 1088 (head 543c60f77)

The Advisor (the `advisor` tool) reviewed last, with the codex and agy findings and their justifications. Its verdict:
not ready for the hosted round until two blockers clear.

1. Row 5 of `justifications.md` was marked fixed on an untested argument; run the coordinated rewrite against the
   gate that reads the audit, and add a test that drives `_check_job` with a differing manifest digest.
2. The pull-request body carried the reading both reviewers refuted, the old test count and the old offline guarantee.
3. The reordered `retain_run.sh` step needs a validate-and-skip on rerun, an error on a partial file set, and a pass
   for runs without `record.json`.

Smaller: a per-job shots factor; a sync test for the duplicated randomization count; confirm that the readout
correction covers the y_h bit. Then read the pull-request checks once on the final head.

Each item's disposition is in `justifications.md` ("Advisor (last)").
