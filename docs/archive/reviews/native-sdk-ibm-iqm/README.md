# Review of the native IBM and IQM SDK comparison tools

Local review of branch `native-sdk-ibm-iqm` before the hosted Codex round. The owner chose Codex as the local
reviewer (question of 2026-11-28); the Advisor runs last. [review-codex.md](review-codex.md) is the Codex report
at head `3ec33a857`, retained as written.

## Dispositions

Each finding was read against the source at the fix head; the fix commit names the mechanism and its test.

| Finding | Disposition | Mechanism and check |
|---|---|---|
| 1. A non-JSON 4xx blocks the retry path | Fixed in `c1d939799` | the HTTP status survives decoding; `test_a_refusal_frees_the_job_whatever_its_body` covers JSON, plain-text and HTML 400 bodies, with tests for a non-JSON success, a 202 without an id and a 429 retry |
| 2. Independent routing can reverse the fractional gain | Fixed in `7fae5a7d7` | `seed_transpiler` and both layouts recorded; a shared-placement mode attributes savings to the gate basis |
| 3. Gates inside conditionals are omitted | Fixed in `7fae5a7d7` | counts and angle checks descend into control-flow blocks (`scripts/ibm_fractional_compare.py:129`) |
| 4. DD standard error too small; memoryless result fixture-specific | Fixed in `6513a68dd`, `a1e204e06` | delta-method multinomial standard error (`scripts/ibm_dd_compare.py:143`); the note scopes the comparison to the tested circuit and placement |
| 5. ZNE readout channel and the 7.09x ratio | Fixed in `6229272db`, `a1e204e06` | folding scope, fit assumptions and scheduled duration reported separately; the note states the readout-bias control (-1.0000 against -0.9266) |
| 6. Readout inversion changes whether N_c is emitted | Fixed in `fa771503e` | `propagate_rem` scales the observed arm variance by 1/(1 - e01 - e10)^2; the test uses the (597, 1000, 500, 1000) arms |
| 7. Duplicate names dropped from totals | Fixed in `caf6a0420` | duplicate circuit names are rejected; `test_native_compile_rejects_duplicate_circuit_names` |
| 8. Three documentation references | Fixed in `a1e204e06` | the IQM note records the transport hash as answered; `docs/PYTHON.md` names the live calibration mode; the untracked design reference is gone |

## Defect found by CI after the fixes

The `tests (scripts)` check failed at `a1e204e06` in
`test_retained_inventory_maps_every_tracked_import_root`, for two reasons:

- `scripts/iqm_native_compile.py` and `scripts/iqm_transport_capture.py` import the `iqm` namespace, which the
  retained inventory mapping lacked. `a85f063c9` regenerates `docs/state/hypercomplex-libraries` under the
  exploratory `gq-max` interpreter (CPython 3.14.9 with iqm-client 34.0.3), where `ci/AGENTS.md` names the pinned
  CI venv extended with the new distribution; the pinned venv holds no iqm-client. `gq-max` also resolves fourteen
  roots that the earlier interpreter could not observe (`cupy` maps to `cupy-cuda12x`, whose row and host version
  14.2.0 come from `gq-max`). Neither `library-defaults` nor `native-sdk-quandela` adds an unmapped root or
  changes a hashed source.
- `scripts/iqm_rem_offline.py` imported two modules that only the case branch holds. `d47c886dd` loads them by
  path from `--analysis-root`, as its usage line already stated, and `5eeaed2db` corrects the decision module's
  directory to `gororoba_quantum/` (`96b0a7b51` adds the test). Run on the retained Garnet run
  `2026-11-28T034418Z-garnet-a5-complex-kernel-garnet-kernel` with the case commit `768f44d62` as analysis root,
  the tool reproduces the note's N_c values 15.9391, 4.8344, 12.1205 and 8.1297 with deltas 0.0.

A first regeneration under a narrower interpreter rewrote eight roles to the fallback summary. `70100adc8` keeps a
retained role whenever the interpreter cannot observe the distribution
(`test_regeneration_under_a_narrower_interpreter_keeps_the_retained_role`).

## Hosted Codex round (head `e7827778c`)

| Thread | Disposition |
|---|---|
| Serial native and fractional compiles (`scripts/iqm_native_compile.py:124`) | Fixed in `e5e0a9df3`: one pool item per circuit through `parallel.ordered_map`; the fractional comparison keeps both arms of a circuit in one item for the shared placement |
| QRNG sources missing from the DD and resilience reports (`scripts/ibm_dd_compare.py:209`) | Fixed in `0b2d88b8f`: both reports write `seed_source` with a `qrng_seeds.seed_record` entry per seed flag |
