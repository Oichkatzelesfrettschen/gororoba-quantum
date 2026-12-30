# Seeds that code names by draw and index

A script or test that resolves `qrng:DRAW#INDEX` holds no seed literal, so the scan of `ci/seed_provenance.py` cannot key it, and a seed
of a simulation or a test has no run record that the runtime section could match. Each such seed is a row here and a
reserved row of [allocations.json](allocations.json) that points at this file.

| Draw | Index | Value | Consumer |
|---|---:|---:|---|
| draw-2026-12-25T163723Z.json | 909 | 11127 | `scripts/iqm_loss_setting_case.py`, PLAN_SEED |
| draw-2026-12-25T163723Z.json | 910 | 36416 | `tests/test_belenos_tuna_next_power.py`, DRAW |
| draw-2026-12-25T163723Z.json | 922 | 57636 | `scripts/iqm_idle_neighbor_case.py`, PLAN_SEED |
| draw-2026-12-25T163723Z.json | 923 | 64016 | `tests/test_iqm_idle_neighbor_case.py`, SEEDS |
| draw-2026-12-25T163723Z.json | 924 | 11749 | `docs/evidence/kingston-frame-angle/operand_angle.py`, SEED |
| draw-2026-12-25T163723Z.json | 961 | 14238 | `gororoba_quantum/kernel_cz_phase.py`, ORDER_SEED |
| draw-2026-12-25T163723Z.json | 962 | 49234 | `scripts/kernel_cz_phase_rule.py`, SIM_SEED |
| draw-2026-12-25T163723Z.json | 963 | 24037 | `tests/test_kernel_cz_phase.py`, SEED |
| draw-2026-12-25T163723Z.json | 966 | 42465 | `docs/evidence/kingston-cz-phase/unused.py`, SEED |
| draw-2026-12-25T163723Z.json | 968 | 7691 | `gororoba_quantum/kernel_cz_growth.py`, ORDER_SEED |
| draw-2026-12-25T163723Z.json | 969 | 65270 | `scripts/kernel_cz_growth_rule.py`, SIM_SEED |
| draw-2026-12-25T163723Z.json | 970 | 56849 | `tests/test_kernel_cz_growth.py`, SEED |
| draw-2026-12-27T195709Z.json | 0 | 31402 | `docs/evidence/kingston-frame-angle/frame_angle_echo.py`, SEED |
| draw-2026-12-27T195713Z.json | 4 | 21008 | `tests/test_kernel_phase_correction.py`, test_readings_of_planted_jobs |
| draw-2026-12-27T195713Z.json | 5 | 62093 | `tests/test_kernel_phase_correction.py`, test_a_control_with_the_same_phase_fails_the_control |
| draw-2026-12-27T195713Z.json | 6 | 30193 | `tests/test_kernel_phase_correction.py`, test_a_second_error_leaves_the_verdict_and_alone_gives_none |
