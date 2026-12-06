# Coarse pull-request counterpart of the Cataldo bracket count (PR 1181): local review

The owner's standing reviewers ran on one brief at head b0bf7a191, read-only, without running Python: codex on
`gpt-daybreak-blue-latest` at medium effort, and agy on `gemini-4-neon-medium` as red team. Both found the
counterpart sound: it checks the same two rectangles with the same three conditions, and `bracket_count` returns a
count only when the 20- and 40-point samplings agree. The Advisor read last.

| Finding | Reviewer | Disposition |
|---|---|---|
| `pr/lint` failed on I001: the inserted constant left two blank lines after the imports; the body wrongly called the finding pre-existing | agy | fixed: one blank line; ruff check, ruff format and mypy pass on the file |
| The body used past tense, omitted exact commands, and counted 1440 solves where the closed perimeter gives 1444 | codex, agy | fixed in the body |
| The failure message read "counts 1, not 1" when only the phase-step condition failed | agy | fixed: the message names both conditions |
| The coarse phase steps may sit close to the 1 rad limit | agy | measured on the compute workstation: largest step 0.326 rad (shift 0) and 0.255 rad (shift 0.3), a threefold margin |
| Both samplings share one grid structure and could miss a narrow phase excursion together | codex | boundary: the audit test keeps the 60/120-point sampling, and the coarse test guards the pull-request budget only |
| Checks ran before the final reformat; pre-commit, the link check and per-call durations were unshown | Advisor | fixed: at d0d709395 ruff, mypy, pytest (calls 13.52 s audit, 1.99 s and 1.81 s coarse), the link check and pre-commit pass on the compute workstation |
