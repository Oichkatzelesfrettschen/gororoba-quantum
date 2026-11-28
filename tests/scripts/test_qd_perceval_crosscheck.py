"""Bounded fixtures for the Perceval cross-checks of the Belenos mesh and the postselected CZ."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import qd_native_circuit as native
import qd_perceval_crosscheck as xc


def small_circuit() -> Any:
    from perceval import BS, PS, Circuit

    return Circuit(2).add(0, PS(0.3)).add(0, BS()).add(0, PS(1.1)).add(0, BS()).add(1, PS(2.0))


def test_a_served_circuit_with_a_symbolic_expression_is_refused_not_evaluated() -> None:
    from perceval import BS, PS, Circuit, P
    from perceval.serialization import serialize

    hostile = P("__import__('os').getcwd()")
    for component in (PS(P("a") * 2 + 1), PS(hostile), BS(theta=P("t"))):
        text = str(serialize(Circuit(2).add(0, component)))
        with pytest.raises(native.NativeCircuitError, match="symbolic"):
            xc.native.circuit_from_text(text)


def test_postselected_cz_success_equals_one_ninth_and_five_minus_four_m_over_nine() -> None:
    for overlap in xc.OVERLAPS:
        for rail_input in xc.RAIL_INPUTS:
            native = xc.cz_success("postprocessed cz", rail_input, overlap)
            if abs(native - xc.our_success(rail_input, overlap)) > 1e-12:
                raise AssertionError((overlap, rail_input, native))


def test_rate_ratio_of_the_native_cz_is_five_minus_four_m() -> None:
    for overlap in xc.OVERLAPS:
        rates = {i: xc.cz_success("postprocessed cz", i, overlap) for i in xc.RAIL_INPUTS}
        ratio = rates["10"] * rates["01"] / (rates["00"] * rates["11"])
        if abs(ratio - (5.0 - 4.0 * overlap)) > 1e-9:
            raise AssertionError((overlap, ratio))


def test_heralded_cz_succeeds_with_two_over_twenty_seven_at_unit_overlap() -> None:
    for rail_input in xc.RAIL_INPUTS:
        if abs(xc.cz_success("heralded cz", rail_input, 1.0) - 2.0 / 27.0) > 1e-12:
            raise AssertionError(rail_input)


def test_a_decomposition_leaves_the_python_generator_at_the_seeded_start_state() -> None:
    import random

    xc.decompose(xc.fourier(4))
    after = random.getstate()
    xc.decompose(xc.fourier(4))
    if random.getstate() != after:
        raise AssertionError("the decomposition did not reseed the generator before its draws")


def test_the_decade_keeps_five_e_minus_sixteen_apart_from_five_e_minus_ten() -> None:
    if xc.decade(5.3e-16) == xc.decade(4.9e-10) or xc.decade(0.0) is not None:
        raise AssertionError((xc.decade(5.3e-16), xc.decade(4.9e-10)))


def test_a_circuit_builds_from_its_text_without_a_perceval_deserializer(monkeypatch: pytest.MonkeyPatch) -> None:
    import perceval.serialization as serialization
    from perceval.serialization import serialize

    original = small_circuit()
    text = str(serialize(original))

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("deserialize reached a circuit string")

    monkeypatch.setattr(serialization, "deserialize", forbidden)
    built = native.circuit_from_text(text)
    difference = np.abs(np.array(built.compute_unitary()) - np.array(original.compute_unitary())).max()
    if built.ncomponents() != original.ncomponents() or difference > 1e-12:
        raise AssertionError((built.ncomponents(), difference))


def test_the_symbolic_template_at_the_circuit_phases_has_fidelity_one() -> None:
    from perceval.utils import Matrix

    circuit = small_circuit()
    template, phases = xc.symbolic_template(circuit)
    target = Matrix(np.array(circuit.compute_unitary()))
    if phases != [0.3, 1.1, 2.0] or xc.start_fidelity(template, phases, target) < 1 - 1e-9:
        raise AssertionError(phases)


def test_a_permuted_phase_list_lowers_the_start_fidelity() -> None:
    from perceval.utils import Matrix

    circuit = small_circuit()
    template, phases = xc.symbolic_template(circuit)
    target = Matrix(np.array(circuit.compute_unitary()))
    swapped = [phases[1], phases[0], phases[2]]
    if xc.start_fidelity(template, swapped, target) > 1 - 1e-6:
        raise AssertionError("a swap of two phases left the fidelity at one")


def test_a_seeded_decomposition_of_a_dense_control_repeats() -> None:
    control = xc.decompose(xc.fourier(8))
    if control["status"] != "circuit" or control["max_abs_error"] > 1e-6:
        raise AssertionError(control)
    if xc.decompose(xc.fourier(8)) != control:
        raise AssertionError("the seeded decomposition did not repeat")
