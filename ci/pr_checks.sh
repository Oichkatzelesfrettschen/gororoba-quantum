#!/bin/sh
# Pull-request checks, one command for .github/workflows/pr.yml and local runs:
#   sh ci/pr_checks.sh lint            Ruff check and format over the code directories
#   sh ci/pr_checks.sh types           mypy over the same directories
#   sh ci/pr_checks.sh tests [ARG...]  pytest without the audit marker, over tests/ except the
#                                      contract suites, or the given paths; -m audit PATH selects
#                                      the marked tests; TEST_REPORT names a JUnit XML file of
#                                      every test's time
#   sh ci/pr_checks.sh contracts [ARG...]  the same pytest over
#                                      tests/gororoba_quantum/test_contract_suites.py
#   sh ci/pr_checks.sh gates [ARG...]  the on-demand gates of ci/gates.json through ci/run_gates.py;
#                                      ARG... passes through (--gates NAME,... runs named gates)
# PYTHON names an interpreter holding the pins; left unset, the host
# environment sh ci/build_host_envs.sh builds serves. The environment below is
# the one the hosted jobs run under.
set -eu
[ $# -ge 1 ] || { echo "usage: sh ci/pr_checks.sh lint|types|tests|gates [ARG...]" >&2; exit 2; }
root=$(cd "$(dirname "$0")/.." && pwd)
# The lane holds the host-environment lock shared until it exits, so sh ci/build_host_envs.sh, which takes it
# exclusively, cannot rebuild the interpreter under a verdict, and a lane started during a rebuild waits for it.
lock=${XDG_CACHE_HOME:-$HOME/.cache}/gororoba-quantum/host-envs.lock
mkdir -p "$(dirname "$lock")"
exec 9>"$lock"
if ! flock -n -s 9; then
    echo "waiting for sh ci/build_host_envs.sh to release $lock" >&2
    flock -s 9
fi
# ci/pins.py resolve_lane holds the lane to an interpreter carrying its pins:
# an explicit PYTHON as named, else the host environment ci/build_host_envs.sh
# builds, else python3. A drifted interpreter exits 2 naming the differing
# pins, since a verdict under other packages says nothing about the pinned run.
PYTHON=$("${PYTHON:-python3}" "$root/ci/pins.py" lane "$1") || exit 2
# A relative interpreter path names a file from the caller's directory, and
# the checks below change directory; dirname keeps a venv's symlinked python.
case $PYTHON in
/*) ;;
*/*) PYTHON=$(cd "$(dirname "$PYTHON")" && pwd)/$(basename "$PYTHON") ;;
esac
export PYTHON
# The interpreter's own bin directory, a venv's, leads PATH for every tool a
# check starts; ci/pinned_tool.py runs ruff and mypy as its modules.
bin=$(dirname "$(command -v "$PYTHON")")
PATH=$bin:$PATH
export PATH
# Qiskit 2.6 Rust TLS plus late-loaded Aer OpenMP need reserved loader capacity.
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1 QISKIT_NUM_PROCS=1
# numpy and OpenBLAS select their kernels from the CPU: every lane computes on
# its native numeric path (docs/design/native-numeric-replay.md).
export GOROROBA_PINS_REQUIRED=1 PYTHONHASHSEED=0 MPLBACKEND=Agg

cd "$root"
code_dirs="ci tests gororoba_quantum scripts kaggle_kernel"

check=$1
shift
case $check in
lint)
	"$PYTHON" ci/pins.py lock
	sh ci/check_agents_chain_size.sh --self-test
	sh ci/check_agents_chain_size.sh
	# The checked Python files outside the code directories: evidence replays and
	# producers under results/ and docs/ that a gate or a ledger binds.
	checked_files="results/live/verify_source_closure.py results/live/verify_source_closure_v2.py results/live/folded_raw_analysis.py results/live/test_folded_raw_analysis.py results/local_compute/mixed_pub_client results/local_compute/verify_evidence.py results/local_compute/check_verify_evidence.py results/local_compute/cpu_branching_reuse_analysis.py results/local_compute/n21_shared_predicate/probe.py results/local_compute/n21_shared_predicate/check_probe.py docs/sources/open_gororoba/check_signed_kite_switching.py results/live/2026-10-13T201757.782152Z/ramsey-xy-trajectory-viewer/check_viewer_binding.py docs/notes/build_host/probe_custatevec.py results/quandela/runs/ascella-mosaiq-update-order-retry/analysis.py results/local-simulation/ascella-serialized-order-replay/producer.py results/local-simulation/ascella-signed-coherence-replay/producer.py docs/evidence/cd-imaginary-sum-conference/tower_bridge.py docs/evidence/cd-star-lattice/external/nauty_replay.py docs/evidence/cd-star-lattice/external/hadamard_replay.py docs/evidence/ascella-order-coefficients/replay.py docs/evidence/albuquerque-majid-convention/am_convention_replay.py docs/evidence/kaplansky-cd-mechanisms/kaplansky_cd_replay.py docs/evidence/least-squares-precision/fp_host.py docs/evidence/least-squares-precision/fp_sweep.py docs/evidence/least-squares-precision/fp_export.py docs/evidence/a5-exceptional-fibers/vb-export-levers/kaggle docs/evidence/a5-char0-transfer/kaggle"
	checked_files="$checked_files docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_rank.py docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_loader_check.py docs/evidence/a5-exceptional-fibers/monomial-ladder/fast_ladder_blocks_resumable.py docs/evidence/a5-exceptional-fibers/monomial-ladder/ladder_checkpoint.py docs/evidence/a5-char0-transfer/transfer_counterexample.py docs/evidence/a5-exceptional-fibers/arc-jets/jet_rank.py"
	checked_files="$checked_files docs/evidence/a5-gram-operator-witnesses/gram_witnesses.py"
	checked_files="$checked_files docs/archive/reviews/a5-242-redesign/g16_dd_reading.py"
	checked_files="$checked_files docs/evidence/pathion-kernel-map/orientation-bit-merged-kingston/readout_qubits.py"
	checked_files="$checked_files docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py"
	checked_files="$checked_files docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_xx_isa.py"
	checked_files="$checked_files docs/evidence/pathion-kernel-map/bit4-idle-phase/fez_forward_scan.py"
	checked_files="$checked_files docs/archive/reviews/a5-successor-routing/rzz-witness/rzz_witness_compare.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/centralizer_components.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_gauss_image.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/kernel_three_plane_zero_divisors.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/gauss_image_quadrics.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/kernel_plane_identities.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/kernel_product_pfaffian_tensor.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/singular_kernel_formula.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_orbit_normal_forms.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_polar_line_module.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_quartic_discriminant.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_line.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/real_nullity_bordered_matrix.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_intersection.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_orbit_types.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_fiber_four.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_plane_incidence.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_rational_charts.py"
	checked_files="$checked_files docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_sl3_chart.py"
	checked_files="$checked_files docs/evidence/a5-char0-transfer/e8_closure_certificate.py docs/evidence/a5-char0-transfer/e8_closure_validation.py"
	checked_files="$checked_files docs/evidence/a5-char0-transfer/arc_jets_qi.py"
	checked_files="$checked_files docs/evidence/a5-char0-transfer/e8_fiber_components_qi.py"
	checked_files="$checked_files docs/evidence/a5-kernel-attachments/composed_limit_sections.py docs/evidence/a5-kernel-attachments/boost_fiber_variation.py docs/evidence/a5-kernel-attachments/nullity8_fiber_import.py docs/evidence/a5-kernel-attachments/real_limit_sets.py docs/evidence/a5-kernel-attachments/sheet_fiber_planes.py docs/evidence/a5-kernel-attachments/kernel_equivariance.py docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py"
	checked_files="$checked_files docs/evidence/a5-exceptional-fibers/quadric-census/symmetry_algebra.py"
	checked_files="$checked_files docs/evidence/a5-kernel-attachments/boost_e8_vb_quadrics.py"
	checked_files="$checked_files docs/evidence/a5-associator-observables/associator_observables.py"
	checked_files="$checked_files docs/evidence/a5-kernel-attachments/symmetry_algebra_qi.py docs/evidence/a5-kernel-attachments/stabilizer_action_qi.py"
	checked_files="$checked_files docs/evidence/a5-exceptional-fibers/arc-jets/jet_rank_v2.py docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_basis_v2.py docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_basis_verify.py"
	checked_files="$checked_files docs/evidence/cd-tower-kernel-certificates/kernel_certificates.py"
	checked_files="$checked_files docs/evidence/a5-quartic-maximum/quartic_identity.py docs/evidence/a5-quartic-maximum/quartic_maximum.py docs/evidence/a5-quartic-maximum/quartic_endpoints.py docs/evidence/cd-gram-wick-transfer/wick_transfer.py docs/evidence/cd-gram-wick-transfer/fifth_moment.py"
	checked_files="$checked_files docs/evidence/a5-gaussian-certificates/gaussian_certificates.py docs/evidence/a5-gaussian-certificates/span_certificate.py docs/evidence/a5-gaussian-certificates/render_span.py"
	checked_files="$checked_files docs/evidence/a5-kernel-attachments/weight_slice_smooth_points.py docs/evidence/a5-kernel-attachments/e8_quadric_nilradical.py docs/evidence/a5-kernel-attachments/e8_component_geometry.py docs/evidence/a5-kernel-attachments/e8_birational_degree.py docs/evidence/a5-kernel-attachments/e8_toric_face_strata.py docs/evidence/a5-kernel-attachments/e8_relation_ideal_orders.py docs/evidence/a5-kernel-attachments/weight_slice_relation_membership.py docs/evidence/a5-kernel-attachments/iso_w8_relation_ideal_orders.py docs/evidence/a5-kernel-attachments/w8_component_models.py docs/evidence/a5-kernel-attachments/g2_derivation_tables.py docs/evidence/a5-char0-transfer/w8_component_arcs_qi.py docs/evidence/a5-char0-transfer/w8_component_arc_matrices_qi.py"
	checked_files="$checked_files docs/evidence/a5-kernel-attachments/weight_slice_quadric_rings.py docs/evidence/a5-kernel-attachments/attaching_maps_resolved.py docs/evidence/a5-kernel-attachments/schur_entry_forms.py"
	checked_files="$checked_files docs/evidence/iqm-garnet-packed-pauli-run/readout_split.py"
	checked_files="$checked_files docs/evidence/cd-block-sign-parity/sign_parity.py docs/evidence/cd-signature-classes/signature_classes.py"
	checked_files="$checked_files docs/evidence/iqm-garnet-packed-pauli-run/settling.py docs/evidence/iqm-garnet-grover-positions/positions.py docs/evidence/iqm-garnet-qb12-models/qb12_models.py"
	checked_files="$checked_files docs/evidence/qi-tuna17-interleaved-rounds/round_fits.py"
	checked_files="$checked_files docs/evidence/qi-tuna17-interleaved-rounds/q12_batches.py"
	checked_files="$checked_files docs/evidence/qi-tuna17-interleaved-rounds/circuit_repeats.py"
	checked_files="$checked_files docs/evidence/tess-tglc-star-model/gls-bins/gls_bins_replay.py"
	checked_files="$checked_files docs/evidence/tess-tglc-star-model/strap_distance.py"
	checked_files="$checked_files docs/evidence/tess-tglc-star-model/post_gap_fresh_fields.py docs/evidence/tess-tglc-star-model/strap_or_scatter.py docs/evidence/tess-tglc-star-model/bin_error_scaling.py"
	checked_files="$checked_files docs/evidence/tess-tglc-star-model/offset_scatter_calibration.py"
	checked_files="$checked_files docs/evidence/tess-tglc-star-model/after_gap_frame_halves.py"
	checked_files="$checked_files docs/evidence/qi-tuna17-interleaved-rounds/readout_context.py"
	checked_files="$checked_files docs/evidence/quandela/seed_recurrence.py"
	checked_files="$checked_files docs/evidence/quandela/noise-model/noise_model.py"
	checked_files="$checked_files docs/evidence/quandela/opening-states/opening_states.py"
	checked_files="$checked_files docs/evidence/quandela/ascella-cz-designs/design_study.py"
	checked_files="$checked_files docs/evidence/qi-tuna17-interleaved-rounds/hypothesis_tests.py"
	checked_files="$checked_files docs/evidence/iqm-garnet-billing-v3/billing_v3.py docs/evidence/iqm-billing-v4/billing_v4.py"
	checked_files="$checked_files docs/evidence/iqm-billing-v4/later_jobs.py"
	checked_files="$checked_files docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/iso_induced_slice_map.py docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/independence.py docs/evidence/a5-exceptional-fibers/structure/grading_characters.py docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-boost-family-p32029/boost_chart_probe.py docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-live-boost/live_boost_arcs.py docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-live-boost/nine_coordinate.py docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/iso_nm_real_limits.py"
	checked_files="$checked_files docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py"
	# Every other Python file of the repository, a new evidence script among them: syntax errors and the names that
	# pyflakes finds undefined or unused. ci/precommit_ruff.py reads this assignment too. ruff passes over a tracked
	# file that .gitignore matches unless the command names it.
	bug_rules="E9,F"
	ignored_files=$(git ls-files -ci --exclude-standard -- '*.py' '*.pyi' '*.ipynb')
	# shellcheck disable=SC2086
	"$PYTHON" ci/pinned_tool.py ruff check --force-exclude --select "$bug_rules" . $ignored_files
	# shellcheck disable=SC2086
	"$PYTHON" ci/pinned_tool.py ruff check $code_dirs $checked_files
	# shellcheck disable=SC2086
	"$PYTHON" ci/pinned_tool.py ruff format --check --target-version py313 $code_dirs $checked_files
	;;
types)
	# mypy resolves the bare sibling imports from gororoba_quantum/. The typed
	# files outside the code directories follow the lint lane's list where
	# their imports resolve.
	typed_files="../results/live/verify_source_closure.py ../results/live/verify_source_closure_v2.py ../results/live/folded_raw_analysis.py ../results/local_compute/verify_evidence.py ../results/local_compute/check_verify_evidence.py ../results/local_compute/cpu_branching_reuse_analysis.py ../results/local_compute/n21_shared_predicate/probe.py ../results/local_compute/n21_shared_predicate/check_probe.py ../docs/sources/open_gororoba/check_signed_kite_switching.py ../results/live/2026-10-13T201757.782152Z/ramsey-xy-trajectory-viewer/check_viewer_binding.py ../docs/notes/build_host/probe_custatevec.py ../results/quandela/runs/ascella-mosaiq-update-order-retry/analysis.py ../results/local-simulation/ascella-serialized-order-replay/producer.py ../docs/evidence/cd-imaginary-sum-conference/tower_bridge.py ../docs/evidence/ascella-order-coefficients/replay.py ../docs/evidence/albuquerque-majid-convention/am_convention_replay.py ../docs/evidence/kaplansky-cd-mechanisms/kaplansky_cd_replay.py ../docs/evidence/least-squares-precision/fp_host.py ../docs/evidence/least-squares-precision/fp_sweep.py ../docs/evidence/least-squares-precision/fp_export.py"
	typed_files="$typed_files ../docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_rank.py ../docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_loader_check.py ../docs/evidence/a5-exceptional-fibers/monomial-ladder/fast_ladder_blocks_resumable.py ../docs/evidence/a5-exceptional-fibers/monomial-ladder/ladder_checkpoint.py ../docs/evidence/a5-char0-transfer/transfer_counterexample.py ../docs/evidence/a5-exceptional-fibers/arc-jets/jet_rank.py"
	typed_files="$typed_files ../docs/evidence/a5-gram-operator-witnesses/gram_witnesses.py"
	typed_files="$typed_files ../docs/evidence/a5-quartic-maximum/quartic_identity.py ../docs/evidence/a5-quartic-maximum/quartic_maximum.py ../docs/evidence/a5-quartic-maximum/quartic_endpoints.py ../docs/evidence/cd-gram-wick-transfer/wick_transfer.py ../docs/evidence/cd-gram-wick-transfer/fifth_moment.py"
	typed_files="$typed_files ../docs/archive/reviews/a5-242-redesign/g16_dd_reading.py"
	typed_files="$typed_files ../docs/evidence/pathion-kernel-map/orientation-bit-merged-kingston/readout_qubits.py"
	typed_files="$typed_files ../docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_idle_phase.py"
	typed_files="$typed_files ../docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_xx_isa.py"
	typed_files="$typed_files ../docs/evidence/pathion-kernel-map/bit4-idle-phase/fez_forward_scan.py"
	typed_files="$typed_files ../docs/archive/reviews/a5-successor-routing/rzz-witness/rzz_witness_compare.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/centralizer_components.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_gauss_image.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/kernel_three_plane_zero_divisors.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/gauss_image_quadrics.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/kernel_plane_identities.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/kernel_product_pfaffian_tensor.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/singular_kernel_formula.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_orbit_normal_forms.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_polar_line_module.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_quartic_discriminant.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_line.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/real_nullity_bordered_matrix.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_intersection.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_orbit_types.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_fiber_four.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_qg_plane_incidence.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_rational_charts.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-bundles-residuals/nullity4_real_polar_sl3_chart.py"
	typed_files="$typed_files ../docs/evidence/a5-char0-transfer/e8_closure_certificate.py ../docs/evidence/a5-char0-transfer/e8_closure_validation.py"
	typed_files="$typed_files ../docs/evidence/a5-char0-transfer/arc_jets_qi.py"
	typed_files="$typed_files ../docs/evidence/a5-char0-transfer/e8_fiber_components_qi.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-attachments/composed_limit_sections.py ../docs/evidence/a5-kernel-attachments/boost_fiber_variation.py ../docs/evidence/a5-kernel-attachments/nullity8_fiber_import.py ../docs/evidence/a5-kernel-attachments/real_limit_sets.py ../docs/evidence/a5-kernel-attachments/sheet_fiber_planes.py ../docs/evidence/a5-kernel-attachments/kernel_equivariance.py ../docs/evidence/a5-kernel-attachments/weight_slice_fiber_relations.py"
	typed_files="$typed_files ../docs/evidence/a5-exceptional-fibers/quadric-census/symmetry_algebra.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-attachments/boost_e8_vb_quadrics.py"
	typed_files="$typed_files ../docs/evidence/a5-associator-observables/associator_observables.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-attachments/symmetry_algebra_qi.py ../docs/evidence/a5-kernel-attachments/stabilizer_action_qi.py"
	typed_files="$typed_files ../docs/evidence/a5-exceptional-fibers/arc-jets/jet_rank_v2.py ../docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_basis_v2.py ../docs/evidence/a5-exceptional-fibers/monomial-ladder/e8_target_basis_verify.py"
	typed_files="$typed_files ../docs/evidence/cd-tower-kernel-certificates/kernel_certificates.py"
	typed_files="$typed_files ../docs/evidence/a5-gaussian-certificates/gaussian_certificates.py ../docs/evidence/a5-gaussian-certificates/span_certificate.py ../docs/evidence/a5-gaussian-certificates/render_span.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-attachments/weight_slice_smooth_points.py ../docs/evidence/a5-kernel-attachments/e8_quadric_nilradical.py ../docs/evidence/a5-kernel-attachments/e8_component_geometry.py ../docs/evidence/a5-kernel-attachments/e8_birational_degree.py ../docs/evidence/a5-kernel-attachments/e8_toric_face_strata.py ../docs/evidence/a5-kernel-attachments/e8_relation_ideal_orders.py ../docs/evidence/a5-kernel-attachments/weight_slice_relation_membership.py ../docs/evidence/a5-kernel-attachments/iso_w8_relation_ideal_orders.py ../docs/evidence/a5-kernel-attachments/w8_component_models.py ../docs/evidence/a5-kernel-attachments/g2_derivation_tables.py ../docs/evidence/a5-char0-transfer/w8_component_arcs_qi.py ../docs/evidence/a5-char0-transfer/w8_component_arc_matrices_qi.py"
	typed_files="$typed_files ../docs/evidence/a5-kernel-attachments/weight_slice_quadric_rings.py ../docs/evidence/a5-kernel-attachments/attaching_maps_resolved.py ../docs/evidence/a5-kernel-attachments/schur_entry_forms.py"
	typed_files="$typed_files ../docs/evidence/iqm-garnet-packed-pauli-run/readout_split.py"
	typed_files="$typed_files ../docs/evidence/cd-block-sign-parity/sign_parity.py ../docs/evidence/cd-signature-classes/signature_classes.py"
	typed_files="$typed_files ../docs/evidence/iqm-garnet-packed-pauli-run/settling.py ../docs/evidence/iqm-garnet-grover-positions/positions.py ../docs/evidence/iqm-garnet-qb12-models/qb12_models.py"
	typed_files="$typed_files ../docs/evidence/qi-tuna17-interleaved-rounds/round_fits.py"
	typed_files="$typed_files ../docs/evidence/qi-tuna17-interleaved-rounds/q12_batches.py"
	typed_files="$typed_files ../docs/evidence/qi-tuna17-interleaved-rounds/circuit_repeats.py"
	typed_files="$typed_files ../docs/evidence/tess-tglc-star-model/gls-bins/gls_bins_replay.py"
	typed_files="$typed_files ../docs/evidence/qi-tuna17-interleaved-rounds/readout_context.py"
	typed_files="$typed_files ../docs/evidence/quandela/seed_recurrence.py"
	typed_files="$typed_files ../docs/evidence/quandela/noise-model/noise_model.py"
	typed_files="$typed_files ../docs/evidence/quandela/opening-states/opening_states.py"
	typed_files="$typed_files ../docs/evidence/quandela/ascella-cz-designs/design_study.py"
	typed_files="$typed_files ../docs/evidence/qi-tuna17-interleaved-rounds/hypothesis_tests.py"
	typed_files="$typed_files ../docs/evidence/iqm-garnet-billing-v3/billing_v3.py ../docs/evidence/iqm-billing-v4/billing_v4.py"
	typed_files="$typed_files ../docs/evidence/iqm-billing-v4/later_jobs.py"
	typed_files="$typed_files ../docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/check_column.py ../docs/evidence/a5-exceptional-fibers/working/runs/iso-lift-column-certificate/independence.py ../docs/evidence/a5-exceptional-fibers/structure/grading_characters.py ../docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-boost-family-p32029/boost_chart_probe.py ../docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-live-boost/live_boost_arcs.py ../docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-live-boost/nine_coordinate.py ../docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py ../docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-induced-map/iso_nm_induced_map.py ../docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-germ-equality/iso_nm_germ_equality.py ../docs/evidence/a5-exceptional-fibers/working/runs/iso-np-chi8-transport/iso_np_chi8_transport.py ../docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/iso_nm_real_limits.py"
	typed_files="$typed_files ../docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-polynomial-chart/iso_nm_polynomial_chart.py"
	cd gororoba_quantum
	# shellcheck disable=SC2086
	"$PYTHON" ../ci/pinned_tool.py mypy . ../scripts ../ci ../tests ../kaggle_kernel $typed_files
	;;
tests | contracts)
	deselect="not audit"
	# The contract suites run in their own job beside tests, so neither job's pytest step reaches its timeout.
	if [ "$check" = contracts ]; then
		set -- tests/gororoba_quantum/test_contract_suites.py "$@"
	elif [ $# -eq 0 ]; then
		# TEST_SHARD splits the suite: K/N by measured time for local runs, core and scripts between two jobs of full.yml.
		case ${TEST_SHARD:-all} in
		all) set -- tests --ignore=tests/gororoba_quantum/test_contract_suites.py ;;
		core) set -- tests --ignore=tests/gororoba_quantum/test_contract_suites.py --ignore=tests/scripts ;;
		scripts) set -- tests/scripts ;;
		*/*)
			files=$("$PYTHON" ci/shard_tests.py "$TEST_SHARD") || exit 2
			deselect="not audit and not nightly"
			# shellcheck disable=SC2086 # one path a line, and no test file name holds a space
			set -- $files
			;;
		*)
			echo "pr_checks.sh: TEST_SHARD must be all, core, scripts or K/N, not $TEST_SHARD" >&2
			exit 2
			;;
		esac
	fi
	log=$(mktemp)
	code=$(mktemp)
	trap 'rm -f "$log" "$code"' EXIT
	# The output streams live, so a job killed at its timeout still shows the run.
	{
		status=0
		# TEST_REPORT names a JUnit XML file that keeps every test's duration for the run.
		"$PYTHON" -B -m pytest -n auto --dist loadgroup -m "$deselect" --durations=25 \
			${TEST_REPORT:+--junitxml="$TEST_REPORT"} "$@" 2>&1 || status=$?
		echo "$status" >"$code"
	} | tee "$log"
	status=$(cat "$code")
	if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
		{
			echo '### Slowest pull-request tests'
			echo '```'
			awk '/slowest 25 durations/ { on = 1 } on { print } on && /^=+ .*(passed|failed|error).* in / { exit }' "$log"
			echo '```'
		} >>"$GITHUB_STEP_SUMMARY"
	fi
	exit "$status"
	;;
gates)
	"$PYTHON" ci/run_gates.py "$@"
	;;
*)
	echo "pr_checks.sh: unknown check $check" >&2
	exit 2
	;;
esac
