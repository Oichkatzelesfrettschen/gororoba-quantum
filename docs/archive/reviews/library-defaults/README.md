# Review of the library defaults and the gq-max lock

Local review of branch `library-defaults` before the hosted Codex round. The owner chose Codex as the local
reviewer (question of 2026-11-28); the Advisor runs last. [review-codex.md](review-codex.md) is the report at head
`2108e63d9`, retained as written except that one citation of a private repository path names the file generically.

## Dispositions

Each finding was read against the source at the fix head.

| Finding | Disposition | Mechanism and check |
|---|---|---|
| 1. The lock cannot recreate the environment | Fixed in `5fbdefa1f`, refreshed in `8571535fe` and the lock commit after it | the lock holds requirement lines only, from `uv pip freeze` with diagnostics off stdout. A dry-run resolve into a fresh CPython 3.14 venv first failed: gq-max holds iqm-pulla 16.0.0, whose IQM requirements conflict with the iqm-client 34.0.3 set (`uv pip check`, four incompatibilities). The lock leaves iqm-pulla out and says why in its header; `uv pip install --dry-run -r docs/notes/gq-max.lock.txt` then resolves (exit 0) |
| 2. Collection routed through the submission wrapper | Fixed in `604c7aa52` | collection runs `live_run.py --collect RUN_DIR` on the pinned interpreter |
| 3. The live map test can skip an installed pyoctonion | Fixed in `1f2923566` | each distribution has its own import gate and table builder; pytest and pytest-xdist are in the lock |
| 4. The map note overstates the live test | Fixed in `999466a2c` | an Evidence column names the live test, the retained table or the sampled record per row; hyprat and SageMath rows added, the SageMath row with the e3, e5, e6 sign flip |
| 5. The engine's two-version equivalence claim | Fixed in `999466a2c`, `3071c49b8` | exhaustive tables at D = 8 and 16 and 3000 sampled pairs per dimension from 32 to 4096 for 0.5.0; the live test covers D = 4 to 64 for the installed release, and no retained record covers 0.7.2 |
| 6. pyoctonion inventory contradicts itself | Fixed in `604c7aa52`, `3071c49b8` | gq-max imports `pyoctonion` and `Octonion_Sedenion` (case-sensitive), checked 2026-11-28; the build host holds both as Arch packages (`pacman -Qq`) |
| 7. The two Python 3.13 Quantum Inspire stacks | Fixed in `db093e1f3`, `3071c49b8` | the replay venv pins 4.1.0, 0.18.5 and qiskit 2.3.1 (`requirements-qi.txt` lines 47 to 49); the Arch package stack carries 4.2.0, 0.18.6 and 2.3.0 |
| 8. Hosted CI uses runner venvs | Fixed in `3071c49b8` | `docs/PYTHON.md` names the per-runner pinned venv (CPython 3.14.7, `.github/actions/pins-venv/action.yml`) and the container of image-bound replays separately |
| 9. Captured SSH warnings in five files | Fixed in `6f4fd5846` | `git diff --check origin/main...HEAD` is clean |

## Hosted Codex round (head `3099ef718`)

| Thread | Disposition |
|---|---|
| Serial basis-pair checks (`tests/gororoba_quantum/test_hypercomplex_library_maps.py:33`) | Fixed in `03694f97c`: one row per left basis index through `parallel.ordered_map`, in row-major order |
| Octonion-Sedenion cases gated on pyoctonion (`:113`) | Fixed in `03694f97c`: a dedicated builder gated on `quaternion` and `Octonion_Sedenion` alone; the digest-bound `scripts/algebra_package_tables.py` keeps its bytes |
