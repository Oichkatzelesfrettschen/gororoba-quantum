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
