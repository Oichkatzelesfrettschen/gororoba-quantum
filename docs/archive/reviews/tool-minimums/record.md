# Minimum versions of the gate tools and their lock

Tier T3, pull request 1632. The brief challenges six claims: the check
names each departure of the lock from its listing; an exact line needs a
reason; the four reasons are true; the runner image and the retained
values stay; the consumers read the lock as before; and the text is true.

## First reader

Gemini Neon high read `3a2ee0825`. It confirms the reasons, the image
digest and the consumers.

| Finding | Disposition |
|---|---|
| Repeated names and names in another case or with `_` pass, and a version with letters ends in an error | Fixed. Both files take one strict form, and each other line is named; tests hold the cases. |
| Trailing zeros make equal versions differ | Fixed. |
| Any comment above an exact line counts as its reason, the header of the file included | Fixed. The comment opens with `# Exact:`. |
| An indented comment fails, and a comment behind a version fails | The first is read now. The second is refused; the reason stands above its line. |
| `docs/PYTHON.md` says uv runs the tools, which a hosted job refuses | Fixed. |
| The text and the manifest table leave out the exact lines and the listing | Fixed. |
| No pull request runs the check | Fixed. The lint lane runs `ci/pins.py lock`. |
| `full.yml` was not dispatched on the branch, as `ci/layout-and-gates.md` asks | Not run. The owner keeps that workflow on its nightly schedule; the tests and contracts lanes ran on a workstation. |
| The repair of node IDs for pytest-xdist 3.8.0 was not checked against 3.9.0 | Removed. From 3.9.0 a worker sends the group names beside the IDs. The test of one group on one worker passes without the repair under 3.9.0 and fails under 3.8.0. |

## Second readers

DeepSeek V4.1 Flash high (paid) and Mistral 5 Flash max read
`3c560d1d2` separately. Both confirm the strict forms, the four reasons,
the unchanged image digest, the consumers and the removed repair.

| Finding | Reader | Disposition |
|---|---|---|
| A reason reaches past a plain comment to the next exact line | both | Fixed, with a test. A comment after an exact line starts afresh. |
| The text calls the exact lines minimum versions | DeepSeek | Fixed in the listing and in `docs/PYTHON.md`. |
| The library inventory reads no `.in` file | both | No change. Its scan takes `*requirements*.txt`, the files an installer reads. |
| A component with a leading zero compares equal | Mistral | No change. The versions are equal, and the environment check compares the text of the lock. |

## Advisor

The Advisor read `ci/pins.py`, the listing, the tests and this record on
2026-12-30, last of the local readers, and ruled that the code holds. It
asked for the comparison of the gates that call `ci/pinned_tool.py`. Of
12, nine pass and three fail under both locks: `sources-120` with 130
findings of ruff each, `sources-121` with two files each, and
`sources-122` with 3 findings of mypy 2.4.1 against 39 of 2.5.0, all in
scripts under `docs/evidence/` that no pull-request lane reads.
