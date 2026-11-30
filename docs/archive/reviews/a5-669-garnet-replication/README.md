# A5-669 Garnet replication (PR 1112): local review

The owner chose codex and grok as local reviewers on 2026-11-30. Both ran read-only on one [brief](brief.md):
[codex on gpt-daybreak-blue-latest at high](codex-daybreak-blue.md) and [grok-4.7 at xhigh](grok-4.7-xhigh.md).

| Finding | Reviewers | Disposition |
|---|---|---|
| `analysis.json` recomputes from the raw files; verdict and controls hold | both | confirmed |
| the rebuild re-chose the layouts of s016, s412 and the s808 null; only the s124 circuits are byte-identical | both | fixed in CASE-approval.md, "Corrections after the local review", and in the PR body |
| the s124 threshold was stated before the run but bound by no digest, and CASE.md entered git after the run | both | fixed: described as a stated threshold applied after the run |
| the star centres on QB8, not QB9 | grok | fixed in the corrections; CASE.md keeps its approved text |
| the mutation falsifier wording | codex | fixed in the script docstring |
| `check` fails under the build host's ci-py3.14.7 | both | boundary: it matches under ALIENWARE iqm-pin, and the parent case fails on that host the same way |
| `OWNER_BOUND_CREDITS` was dead state | both | removed from the wrapper |
| the mock billed cell | grok | fixed: 3 s billed, 0 credits |
| s124 unsubtracted z 2.95, half-split z 2.97 and 3.77, s016-cplx half-to-half z 3.52 | both | recorded in the corrections |
