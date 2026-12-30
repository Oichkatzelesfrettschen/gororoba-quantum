"""Tests whose outcome depends on the platform, each a strict expected failure where its cause holds.

tests/conftest.py marks every node ID below with ``pytest.mark.xfail(strict=True)`` on the platforms it names, so a
listed test that starts passing there fails the run and its entry comes out. A platform is ``sys.platform`` and
``platform.machine()`` joined by a hyphen: ``linux-aarch64`` for the ubuntu-26.04-arm runner (numpy on OpenBLAS),
``darwin-arm64`` for macos-26 (numpy on Accelerate). The x64 runners and the build host match no entry.

Two causes recur. A Linux interface (``/proc``, ``time.CLOCK_BOOTTIME``) is absent on macOS. A retained record or
a byte-identity check holds the bits of the x64 numeric identity that wrote it, while another identity rounds
differently: an optimizer or root finder takes another sequence of points. Retained bytes stay immutable, so these wait
for the cross-identity comparator of docs/design/native-numeric-replay.md (plan step semantic-comparator). The
photonic-template phase pairs that land on the other branch of np.angle compare through their unitary
(qd_teleportation_rehearsal.close_request) and need no entry.

RUNNER_IMAGE names the tests that rebuild retained bytes written in the runner image (ci/runner_image.sh). The libm of
another host rounds differently, so tests/conftest.py marks them runner_image and audit: gate core-615 deselects the
runner_image mark, and gate core-runner-image-tests runs those tests inside the image.
"""

from __future__ import annotations

MACOS = frozenset({"darwin-arm64"})

IDENTITY = "the retained bytes hold the x64 numeric identity; arm64 rounds differently"
PROC = "reads /proc, a Linux interface macOS lacks"
BOOTTIME = "the bounded lock times its expiry with time.CLOCK_BOOTTIME, a Linux clock macOS lacks"

EXPECTED: dict[str, tuple[frozenset[str], str]] = {
    "tests/scripts/test_belenos_mode_swap_interleaved.py::"
    "test_retained_requests_rebuild_and_bind_to_the_packed_and_swapped_unitaries": (MACOS, IDENTITY),
    "tests/scripts/test_qi_pathion_one_cz_null.py::test_b0_replay_is_byte_equal_to_the_retained_circuit": (
        MACOS,
        IDENTITY,
    ),
    "tests/gororoba_quantum/test_composite_placement.py::"
    "test_groups_without_per_placement_laws_plan_byte_identically[design_a]": (MACOS, IDENTITY),
    "tests/gororoba_quantum/test_composite_placement.py::"
    "test_groups_without_per_placement_laws_plan_byte_identically[design_c_8_1_4]": (MACOS, IDENTITY),
    "tests/test_msq_envelope.py::test_batched_brentq_replays_scipy_brentq": (
        MACOS,
        "after equal objective values the batched interpolation step and SciPy's compiled brentq step differ by 2 ulp"
        " (row 15, point 3); hypothesis: the macOS arm64 SciPy build contracts that step into fused multiply-adds",
    ),
    "tests/scripts/test_bdsc_null_calibration.py::"
    "test_a_mutated_batched_path_differs_from_the_scalar_analyse[square-numpy_square]": (
        MACOS,
        "the numpy_square mutant changes 3 of the 4,600 squares this test computes under macOS libm, and the"
        " batched statistics still read equal to the scalar analysis",
    ),
    "tests/gororoba_quantum/test_readout_actor_family.py::"
    "test_full_width_collection_includes_input_and_parsing_memory": (MACOS, PROC),
    "tests/gororoba_quantum/test_readout_actor_family.py::test_approval_registry_parent_is_synced_before_marker": (
        MACOS,
        PROC,
    ),
    "tests/test_a5_fiber_rank_v9.py::test_singular_inherits_the_directory_lock": (MACOS, PROC),
    "tests/scripts/test_qi_tuna_bounded_lock.py::test_acquired_lock_excludes_a_second_descriptor_and_releases": (
        MACOS,
        BOOTTIME,
    ),
    "tests/scripts/test_qi_tuna_bounded_lock.py::test_real_lock_contention_expires_before_entering_guard": (
        MACOS,
        BOOTTIME,
    ),
    "tests/scripts/test_qi_tuna_bounded_lock.py::test_exception_inside_guard_releases_the_lock": (MACOS, BOOTTIME),
    "tests/scripts/test_qi_tuna_bounded_lock.py::test_expiry_immediately_after_acquisition_releases_the_lock": (
        MACOS,
        BOOTTIME,
    ),
}

RUNNER_IMAGE = frozenset(
    {
        "tests/scripts/test_ascella_pathion_mesh_persistence.py::test_the_persistence_plan_rebuilds",
        "tests/scripts/test_belenos_suppression_case.py::test_full_check",
        "tests/scripts/test_belenos_suppression_case.py::test_retained_job_files_equal_the_builders_bytes",
        "tests/scripts/test_iqm_complex_kernel_case.py::test_builder_regenerates_the_retained_case",
        "tests/scripts/test_qi_pathion_null_rotation_scan.py::test_the_committed_case_matches_the_build",
        "tests/test_iqm_measurement_diagnostic.py::test_retained_case_checks_and_rebuilds",
        "tests/test_iqm_measurement_sequence.py::test_retained_calibration_set_reproduces_the_selection_and_the_case",
        "tests/test_iqm_measurement_sequence.py::test_retained_case_checks_and_holds_six_uncoupled_qubits",
        "tests/test_iqm_measurement_sequence.py::test_selector_reproduces_the_retained_analyses_byte_for_byte",
    }
)
