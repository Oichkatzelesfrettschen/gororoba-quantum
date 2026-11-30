"""Check coherent phases, weighted blocks and fused templates against independent operator actions."""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest
from qiskit.quantum_info import Operator, Statevector

import cd_core
from coherent_cd_sign import associator_oracle, associator_return, sign_oracle
from pathion_attachment_probe import E8_TERMS, W8_TERMS, Arc, contact_probe, weighted_block
from pathion_four_term_block import FourBlock, input_label, output_label
from pathion_kernel_map import OPERANDS, ORIENTATION, TWINS, kernel_map_template
from pathion_kernel_map_fusion import fused_kernel_map_template
from pathion_projector_trace import COSETS, PAIRS, controlled_kernel_reflection, kernel_reflection, trace_quadrature


@pytest.mark.parametrize("width", range(1, 7))
def test_restored_labels_and_phase(width: int) -> None:
    # Distinct positive magnitudes detect label permutations that preserve a uniform input.
    dim = 1 << width
    values = np.arange(1, dim * dim + 1, dtype=float)
    state = Statevector(values / np.linalg.norm(values))
    circuit = sign_oracle(width)
    expected = [cd_core.cd_sign(dim, z % dim, z // dim) for z in range(dim * dim)]
    np.testing.assert_allclose(state.evolve(circuit).data / state.data, expected, rtol=0, atol=1e-9)
    np.testing.assert_equal(circuit.num_qubits, 2 * width)


@pytest.mark.parametrize("width", (1, 2, 3))
def test_associator_phase(width: int) -> None:
    dim = 1 << width
    values = np.arange(1, dim**3 + 1, dtype=float)
    state = Statevector(values / np.linalg.norm(values))
    expected = [math.prod(cd_core.triple_sign(dim, p, q, r)) for r, q, p in itertools.product(range(dim), repeat=3)]
    observed = state.evolve(associator_oracle(width)).data / state.data
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-10)
    np.testing.assert_equal(-1 in expected, width == 3)
    probability = Statevector(associator_return(width, measure=False)).probabilities()[0]
    np.testing.assert_allclose(probability, (sum(expected) / dim**3) ** 2, atol=1e-13)


def test_omitting_controlled_swaps_changes_the_octonion_sign() -> None:
    original = sign_oracle(3)
    mutant = original.copy_empty_like()
    for inst in original.data:
        if inst.operation.name != "cswap":
            mutant.append(inst)
    uniform = Statevector.from_label("+" * 6)
    np.testing.assert_equal(np.allclose(uniform.evolve(mutant).data, uniform.evolve(original).data), False)


def test_inverse_swaps_restore_labels() -> None:
    original = sign_oracle(3)
    mutant = original.copy_empty_like()
    for inst in original.data[:-2]:
        mutant.append(inst)
    state = Statevector.from_int(33, 64)
    np.testing.assert_equal(np.argmax(state.evolve(mutant).probabilities()), 40)
    np.testing.assert_equal(np.argmax(state.evolve(original).probabilities()), 33)


@pytest.mark.parametrize(("terms", "signs"), [(W8_TERMS, (1, 1, 1, -1)), (E8_TERMS, (1, 1, 1, 1))])
@pytest.mark.parametrize("b", [0, 0.125, 1, 2.25])
def test_weighted_operator(terms: tuple[int, int, int, int], signs: tuple[int, int, int, int], b: float) -> None:
    coeffs = [0.0] * 32
    for i, s, magnitude in zip(terms, signs, (1, 1, b, b), strict=True):
        coeffs[i] = s * magnitude
    full = np.array(cd_core.left_mult_matrix(32, coeffs))
    for k in range(32):
        block = FourBlock("test", terms, k)
        cols = [input_label(block, i) for i in range(4)]
        if min(cols) != k:
            continue
        rows = [output_label(block, i) for i in range(4)]
        encoded = Operator(weighted_block(block, b, signs)).data[:4, :4]
        np.testing.assert_allclose(encoded, full[np.ix_(rows, cols)] / (2 * (1 + b)), rtol=0, atol=1e-13)


@pytest.mark.parametrize("e", [0.0, 0.01, 0.25, 0.5, 1.0])
@pytest.mark.parametrize("arc", ["w8-n-minus", "e8-vb"])
@pytest.mark.parametrize("corrected", [False, True])
def test_contact_probability(arc: Arc, e: float, corrected: bool) -> None:
    observed = Statevector(contact_probe(arc, e, corrected=corrected, measure=False)).probabilities()[:4].sum()
    expected = e**2 / (2 * (2 - e) ** 2) if arc == "w8-n-minus" else e**2 / (1 + e) ** 2
    if arc == "e8-vb" and corrected:
        expected *= e**2 / (1 + e**2)
    np.testing.assert_allclose(observed, expected, rtol=1e-11, atol=1e-18)


@pytest.mark.parametrize("operand", OPERANDS + tuple(pair[0] for pair in TWINS))
@pytest.mark.parametrize(
    ("cocycle_free", "skeleton", "flip"),
    [(False, False, None), (False, False, 3), (True, False, None), (False, True, None)],
)
def test_fused_template(operand: tuple[int, int, int], cocycle_free: bool, skeleton: bool, flip: int | None) -> None:
    old = kernel_map_template(operand, cocycle_free=cocycle_free, skeleton=skeleton, flip_input=flip, measure=False)
    new = fused_kernel_map_template(
        operand, cocycle_free=cocycle_free, skeleton=skeleton, flip_input=flip, measure=False
    )
    np.testing.assert_equal(new.count_ops().get("diagonal", 0), 1)
    for phase in (0, 0.7, np.pi):
        np.testing.assert_allclose(
            Operator(new.assign_parameters({ORIENTATION: phase})).data,
            Operator(old.assign_parameters({ORIENTATION: phase})).data,
            rtol=0,
            atol=3e-13,
        )


def test_measurement_wiring_and_domains() -> None:
    old = kernel_map_template(OPERANDS[0])
    new = fused_kernel_map_template(OPERANDS[0])
    np.testing.assert_equal(new.data[-6:] == old.data[-6:], True)
    for bad_weight in (-1.0, math.inf, math.nan):
        with pytest.raises(ValueError):
            weighted_block(FourBlock("w8", W8_TERMS, 0), bad_weight, (1, 1, 1, -1))
    with pytest.raises(ValueError):
        sign_oracle(0)


def test_fusion_below_a5() -> None:
    old = kernel_map_template((1, 10, -1), dim=16, measure=False).assign_parameters({ORIENTATION: 0.5})
    new = fused_kernel_map_template((1, 10, -1), dim=16, measure=False).assign_parameters({ORIENTATION: 0.5})
    np.testing.assert_allclose(Operator(new).data, Operator(old).data, rtol=0, atol=3e-13)


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("omit_middle", [False, True])
def test_compressed_imaginary_trace(reverse: bool, omit_middle: bool) -> None:
    contrasts = []
    for coset in COSETS:
        for basis_input in range(4):
            circuit = trace_quadrature(coset, basis_input, reverse=reverse, omit_middle=omit_middle, measure=False)
            p0 = Statevector(circuit).probabilities([2])[0]
            contrasts.append(2 * p0 - 1)
    np.testing.assert_equal(len(contrasts), 32)
    direction = 0 if omit_middle else (-1 if reverse else 1)
    np.testing.assert_allclose(np.mean(contrasts), direction * 5 / 8, atol=2e-12)
    expected = [1 if c in (4, 5, 12, 13) else 1 / 4 for c in COSETS]
    np.testing.assert_allclose(
        np.asarray(contrasts).reshape(8, 4).mean(axis=1), direction * np.array(expected), atol=2e-12
    )


def test_controlled_reflections_on_the_complete_basis() -> None:
    for coset, pair in itertools.product(COSETS, PAIRS):
        expected = np.eye(8, dtype=complex)
        expected[4:, 4:] = kernel_reflection(coset, pair)
        np.testing.assert_allclose(Operator(controlled_kernel_reflection(coset, pair)).data, expected, atol=1e-13)
