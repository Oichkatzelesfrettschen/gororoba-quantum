# Review of the Perceval-native Quandela tools

Local red-team review of branch `native-sdk-quandela` before the hosted Codex round. The owner chose agy (Neon) as the
local reviewer (question of 2026-11-28); the Advisor runs last. [review-agy.md](review-agy.md) is the report at head
`e37c8461a`, retained as written.

## Dispositions

Each finding was read against the source at the fix head `1fc9f0f0e`.

| Finding | Disposition | Mechanism and check |
|---|---|---|
| 1. `perceval.serialization.deserialize` on service data | Fixed in `7a08eccf6`, `cd8b8abf4` | `scripts/qd_native_circuit.py` builds the served circuit from the decoded couplers and numeric phases; no served string reaches a Perceval deserializer. `qd_offline_mitigation.body_state` compares the sent mitigations text exactly and decodes nothing |
| 2. Unseeded decomposition retries | Fixed in `7a08eccf6`, `1fc9f0f0e` | every `Circuit.decomposition` call is seeded from value 0 of `docs/evidence/anu_qrng/draw-2026-11-28T081947Z.json`; the note states which calls draw random starts |
| 3. `DetectorBalancing` is the identity on threshold runs | Fixed in `1fc9f0f0e` | the note states that unit-efficiency threshold detectors make balancing the identity for every photon number, and that a balancing claim needs calibrated per-mode efficiencies |
| 4. `optimizer_check` never checks `mesh_phases` | Fixed in `7a08eccf6` | the optimizer starts from `qd_belenos_mesh.mesh_phases` (`first_guess`), so a permuted order fails the check |
| 5. Manifest read in place of the sent body; self-test `and`; literal seeds | Fixed in `1b69df672` | the mitigation state comes from `job-body.json`; the self-test condition reads `or`; the self-test and test seeds are values 1 to 3 of the same draw |
| 6. Rounded `max_abs_difference`; unretained rows | Fixed in part in `7a08eccf6`; Boundary for the rest | the record keeps `max_abs_difference_decade`. Boundary: the replay and off-cone rows of `docs/notes/quandela/perceval-native-integration.md` name their source branch `qd-belenos-offcone-mechanisms-case`; their records land with pull request 1038 |
| 7. Nits | Fixed in `cd8b8abf4`, `7a08eccf6`, except the dark-click item | `read_perfs` requires the transmission and `t_out` keys; `read_run` validates the run; the CZ law imports `rail_rate_ratio`; the test exercises `allow_error=True`. Refuted by `scripts/qd_live_noise_sim.py:220` (`pulses = samples / served_perf`): `expected_counts` divides by the observed efficiency because `samples / served_perf` is the acquisition's pulse count, which sets its dark-click exposure; a simulated efficiency would describe another run |

The seeds of draw `081947Z` (values 0 to 3) have no other user: the native IBM and IQM branch takes none of them.

## Hosted Codex round (head `53c72c71c`)

| Thread | Disposition |
|---|---|
| Historical replays inside the behavioral suite (`tests/scripts/test_qd_live_noise_sim.py:90`) | Fixed in `b070e8e47`: three on-demand gates replay the retained records, and the suite tests the same functions on constructed fixtures. The gates bind their records in the runner-image ledger (`2c5e8b9f6`): `runner_image_records.py write` reproduced each record's bytes in the runner image before `add` |
| Serial cone readings (`scripts/qd_live_noise_sim.py:305`) | Fixed in `c0481e04e`: one `Entry` per served entry through `parallel.ordered_map`; `core-quandela-live-noise-sim-replay` matches the retained record |

CI at `b070e8e47` caught a fixture that stubbed `mesh_lib.decode` and emptied the circuit the simulator builds;
the fixture keeps the decoded elements since the ledger commit's parent.
