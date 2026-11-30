"""The Iso-specific parts of the induced slice map of Iso -> N+-, on constructed inputs.

The retained records, logs and digest list are read on demand by the gate core-a5-iso-induced-slice-map-records of
ci/gates.json (iso_induced_slice_map.py --verify), and the Singular runs replay through run_iso_induced.sh. The Singular
stages and readers that this module takes from the W8 module are tested in tests/test_a5_w8_induced_slice_map.py.
"""

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/iso_induced_slice_map.py"
)
SIGNS = [1] * 5 + [-1] * 10 + [1, 1]


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("a5_iso_induced_slice_map", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def header(path: Path, generators: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "ring r=32009,(t2,t3),dp;\nideal J=t2^2-t3^2;\nideal G=" + ",\n".join(generators) + ";\n", encoding="utf-8"
    )


def canonical(tmp_path: Path, minus: list[list[str]], plus: list[str]) -> dict[int, str]:
    """Writes one iso-nm and one iso-np header per prime directory; minus holds the nm generators of each prime."""
    found = {}
    for index, (prime, generators) in enumerate(zip((32009, 32029), minus, strict=True)):
        directory = f"inputs/p{index}"
        text_plus = plus
        header(tmp_path / directory / "iso-nm.sing", generators)
        header(tmp_path / directory / "iso-np.sing", text_plus)
        found[prime] = directory
    for directory in found.values():
        for name in ("iso-nm.sing", "iso-np.sing"):
            path = tmp_path / directory / name
            path.write_text(path.read_text(encoding="utf-8").replace("32009", "PRIME"), encoding="utf-8")
    for prime, directory in found.items():
        for name in ("iso-nm.sing", "iso-np.sing"):
            path = tmp_path / directory / name
            path.write_text(path.read_text(encoding="utf-8").replace("PRIME", str(prime)), encoding="utf-8")
    return found


def test_the_sign_vector_is_read_from_the_canonical_headers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    plus = [f"t2*t3^{k}" for k in range(1, 18)]
    minus = [("-" if sign < 0 else "") + term for sign, term in zip(SIGNS, plus, strict=True)]
    monkeypatch.setattr(mod, "FIBERS", tmp_path)
    monkeypatch.setattr(mod, "CANONICAL", canonical(tmp_path, [minus, minus], plus))
    if mod.header_signs() != SIGNS:
        raise AssertionError("the agreeing canonical headers do not give the sign vector")


def test_sign_vectors_that_differ_between_primes_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    plus = [f"t2*t3^{k}" for k in range(1, 18)]
    minus = [("-" if sign < 0 else "") + term for sign, term in zip(SIGNS, plus, strict=True)]
    monkeypatch.setattr(mod, "FIBERS", tmp_path)
    monkeypatch.setattr(mod, "CANONICAL", canonical(tmp_path, [minus, plus], plus))
    with pytest.raises(RuntimeError):
        mod.header_signs()


def test_a_generator_that_is_not_a_signed_image_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    plus = [f"t2*t3^{k}" for k in range(1, 18)]
    minus = ["2*t2*t3", *plus[1:]]
    monkeypatch.setattr(mod, "FIBERS", tmp_path)
    monkeypatch.setattr(mod, "CANONICAL", canonical(tmp_path, [minus, minus], plus))
    with pytest.raises(RuntimeError):
        mod.header_signs()


def test_a_cell_reads_a_file_in_the_other_convention_through_the_signs(monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    monkeypatch.setattr(mod, "header_signs", lambda: SIGNS)
    ones = [1] * 17
    if not ([mod.cell_signs("im", prime) for prime in (32009, 32029, 32057)] == [SIGNS, SIGNS, ones]):
        raise AssertionError('expected: [mod.cell_signs("im", prime) for prime in (32009, 32029, 32057)] == [S')
    if not ([mod.cell_signs("ip", prime) for prime in (32009, 32029, 32057)] == [ones, ones, SIGNS]):
        raise AssertionError('expected: [mod.cell_signs("ip", prime) for prime in (32009, 32029, 32057)] == [o')
    if not ([mod.cell_signs("im", prime, wrong=True) for prime in (32009, 32029, 32057)] == [ones, ones, SIGNS]):
        raise AssertionError('expected: [mod.cell_signs("im", prime, wrong=True) for prime in (32009, 32029, 3')
    if not ([mod.cell_signs("ip", prime, wrong=True) for prime in (32009, 32029, 32057)] == [SIGNS, SIGNS, ones]):
        raise AssertionError('expected: [mod.cell_signs("ip", prime, wrong=True) for prime in (32009, 32029, 3')


def test_every_check_pairs_a_control_at_the_other_root_and_a_convention_control() -> None:
    mod = load()
    items = mod.reductions()
    checks = [item for item in items if item[0] == "check"]
    if not (len(checks) == 6 and len(items) == 18):
        raise AssertionError("expected: len(checks) == 6 and len(items) == 18")
    for _kind, cell, prime, root in checks:
        if ("control", cell, prime, prime - root) not in items:
            raise AssertionError('expected: ("control", cell, prime, prime - root) in items')
        if ("convention", cell, prime, root) not in items:
            raise AssertionError('expected: ("convention", cell, prime, root) in items')


def test_a_convention_control_must_fail_like_a_control() -> None:
    mod = load()
    failing = [
        "RESULT transported modulo header 53 header modulo transported 61",
        "INDUCED VERDICT p 32009 root 10754 FAIL",
    ]
    passing = [
        "RESULT transported modulo header 0 header modulo transported 0",
        "INDUCED VERDICT p 32009 root 10754 PASS",
    ]
    if not (mod.reduction_good("convention", 32009, 10754, failing)):
        raise AssertionError('expected: mod.reduction_good("convention", 32009, 10754, failing)')
    if not (not mod.reduction_good("convention", 32009, 10754, passing)):
        raise AssertionError('expected: not mod.reduction_good("convention", 32009, 10754, passing)')
    if not (mod.reduction_good("check", 32009, 10754, passing)):
        raise AssertionError('expected: mod.reduction_good("check", 32009, 10754, passing)')
    if not (not mod.reduction_good("check", 32009, 10754, failing)):
        raise AssertionError('expected: not mod.reduction_good("check", 32009, 10754, failing)')


def test_the_zeroed_control_mutation_zeroes_one_identity_pair() -> None:
    mod = load()
    text = "RESULT control identity 68 68 control perturbed 18 53\n"
    if not (mod._zero_control(text) == "RESULT control identity 0 0 control perturbed 18 53\n"):
        raise AssertionError('expected: mod._zero_control(text) == "RESULT control identity 0 0 control pertur')
