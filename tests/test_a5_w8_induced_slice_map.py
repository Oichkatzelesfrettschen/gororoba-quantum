"""The W8-specific parts of the induced slice map of W8 -> N+-, on constructed inputs.

The retained records, logs and digest list are read on demand by the gate core-a5-w8-induced-slice-map-records of
ci/gates.json (w8_induced_slice_map.py --verify), and the Singular runs replay through run_w8_induced.sh. The checks
that this module shares with the X module (reduction_good, record_problems, digest_problems) are tested in
tests/test_a5_x_induced_slice_map.py.
"""

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/w8_induced_slice_map.py"
)
SIGNS = [-1] * 22 + [1, 1]


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("a5_w8_induced_slice_map", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def witnesses(path: Path, vectors: list[list[int]]) -> Path:
    rows = [
        {"kind": "sign-isomorphism", "prime": prime, "from": "W8 -> N-", "to": "W8 -> N+", "G_signs": signs, "ok": True}
        for prime, signs in zip((32009, 32029), vectors, strict=True)
    ]
    rows.append({"kind": "header-pair", "fiber": "W8 -> N-", "ok": True})
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    return path


def test_the_sign_vector_is_read_when_the_rows_agree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    monkeypatch.setattr(mod, "WITNESSES", witnesses(tmp_path / "w.jsonl", [SIGNS, SIGNS]))
    if mod.header_signs() != SIGNS:
        raise AssertionError("the agreeing sign rows are not read")


@pytest.mark.parametrize(
    "vectors",
    [
        [SIGNS, [1] + SIGNS[1:]],
        [SIGNS[:-1], SIGNS[:-1]],
        [[2] + SIGNS[1:], [2] + SIGNS[1:]],
    ],
    ids=["rows-disagree", "short-vector", "entry-not-a-sign"],
)
def test_the_sign_vector_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, vectors: list[list[int]]) -> None:
    mod = load()
    monkeypatch.setattr(mod, "WITNESSES", witnesses(tmp_path / "w.jsonl", vectors))
    with pytest.raises(RuntimeError):
        mod.header_signs()


def test_one_sign_row_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    path = tmp_path / "w.jsonl"
    path.write_text(
        json.dumps({"kind": "sign-isomorphism", "from": "W8 -> N-", "to": "W8 -> N+", "G_signs": SIGNS, "ok": True})
        + "\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(mod, "WITNESSES", path)
    with pytest.raises(RuntimeError):
        mod.header_signs()


def record(cell: str) -> dict[str, object]:
    identity = [["1" if row == column else "0" for column in range(24)] for row in range(24)]
    return {"source": cell, "relations": ["RELATION 1,2:1 3,4:-1"], "map": identity}


@pytest.mark.parametrize(("cell", "expected"), [("wm", [1] * 24), ("wp", SIGNS)])
def test_the_header_transport_follows_the_basepoint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, cell: str, expected: list[int]
) -> None:
    mod = load()
    monkeypatch.setattr(mod, "WITNESSES", witnesses(tmp_path / "w.jsonl", [SIGNS, SIGNS]))
    header = tmp_path / "k2.rel"
    header.write_text("ideal K2=y(1)*y(2)-y(3)*y(4);\n", encoding="utf-8")
    monkeypatch.setattr(mod, "FIBERS", tmp_path)
    monkeypatch.setattr(mod, "HEADERS", {32009: "k2.rel"})
    monkeypatch.setattr(mod, "cone", lambda _cell: (6, 50))
    text = mod.check_script(record(cell), 32009, 10754)
    transport = ",".join(f"{sign}*y({index + 1})" for index, sign in enumerate(expected))
    if f"map hs=r,{transport}; ideal KH=hs(KH0);" not in text:
        raise AssertionError(f"the {cell} header is not transported by {expected}")
    if "ideal KH0=y(1)*y(2)-y(3)*y(4);" not in text:
        raise AssertionError("the header relation file is not read")


def test_a_root_that_is_not_a_square_root_of_minus_one_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = load()
    monkeypatch.setattr(mod, "cone", lambda _cell: (6, 50))
    with pytest.raises(RuntimeError):
        mod.check_script(record("wm"), 32009, 10755)


def test_the_cells_cover_both_basepoints_and_every_reduction_pairs_a_control() -> None:
    mod = load()
    if mod.CELLS != {"wm": "N-", "wp": "N+"}:
        raise AssertionError(mod.CELLS)
    items = mod.reductions()
    checks = [(cell, prime, root) for kind, cell, prime, root in items if kind == "check"]
    controls = [(cell, prime, prime - root) for kind, cell, prime, root in items if kind == "control"]
    if sorted(checks) != sorted(controls) or len(checks) != 6:
        raise AssertionError("each check needs one control at the other root")


def test_strict_digests_reject_repeats_and_subdirectories_and_admit_pycache(tmp_path: Path) -> None:
    import hashlib

    mod = load()
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    digest = hashlib.sha256(b"a\n").hexdigest()
    (tmp_path / "sha256.txt").write_text(f"{digest}  a.txt\n", encoding="utf-8")
    (tmp_path / "__pycache__").mkdir()
    if mod.strict_digest_problems(tmp_path) != []:
        raise AssertionError("a clean directory with __pycache__ is rejected")
    (tmp_path / "sha256.txt").write_text(f"{'0' * 64}  a.txt\n{digest}  a.txt\n", encoding="utf-8")
    if not any("listed twice" in p for p in mod.strict_digest_problems(tmp_path)):
        raise AssertionError("a repeated digest line passes")
    (tmp_path / "sha256.txt").write_text(f"{digest}  a.txt\n", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    if not any("subdirectory" in p for p in mod.strict_digest_problems(tmp_path)):
        raise AssertionError("a subdirectory passes")


@pytest.mark.parametrize(
    ("lines", "bad"),
    [(["RESULT done 1"], False), (["? error", "RESULT done 1"], True), (["RESULT x"], True)],
    ids=["clean", "error-line", "no-end-marker"],
)
def test_log_problems_need_the_end_marker_and_no_error_line(lines: list[str], bad: bool) -> None:
    mod = load()
    if (mod.log_problems("x.log", lines, "RESULT done 1") != []) != bad:
        raise AssertionError(lines)


def test_a_sign_flip_reduction_must_fail_like_a_control() -> None:
    mod = load()
    failing = [
        "RESULT transported modulo header 36 header modulo transported 70",
        "INDUCED VERDICT p 32009 root 10754 FAIL",
    ]
    passing = [
        "RESULT transported modulo header 0 header modulo transported 0",
        "INDUCED VERDICT p 32009 root 10754 PASS",
    ]
    if not mod.reduction_good("signflip", 32009, 10754, failing):
        raise AssertionError("a failing sign-flip reduction is rejected")
    if mod.reduction_good("signflip", 32009, 10754, passing):
        raise AssertionError("a passing sign-flip reduction is accepted")
    if len([item for item in mod.reductions() if item[0] == "signflip"]) != 3:
        raise AssertionError("one sign-flip reduction per prime")


def test_the_control_line_parses_six_counts() -> None:
    mod = load()
    line = "RESULT control identity 144 143 control perturbed 26 66 control header generators 1 and 2 swapped 101 119"
    match = mod.CONTROLS.match(line)
    if match is None or [int(v) for v in match.groups()] != [144, 143, 26, 66, 101, 119]:
        raise AssertionError(line)


def write_cell(directory: Path, cell: str, rows: list[list[str]], relations: list[str]) -> None:
    (directory / f"induced-{cell}.json").write_text(json.dumps({"map": rows, "relations": relations}), encoding="utf-8")


@pytest.mark.parametrize(
    ("plus_rows", "plus_relations", "good"),
    [
        ([["-1", "0"], ["0", "(-i)"]], ["RELATION 1,2:(i) 2,2:1"], True),
        ([["-1", "0"], ["0", "(2*i)"]], ["RELATION 1,2:(i) 2,2:1"], False),
        ([["-1", "0"], ["0", "(-i)"]], ["RELATION 1,2:(i) 2,2:3"], False),
    ],
    ids=["signed-image", "map-not-signed", "quadric-not-carried"],
)
def test_the_transport_identity_needs_a_signed_map_and_carried_quadrics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, plus_rows: list[list[str]], plus_relations: list[str], good: bool
) -> None:
    mod = load()
    write_cell(tmp_path, "wm", [["1", "0"], ["0", "(i)"]], ["RELATION 1,2:(-i) 2,2:1"])
    write_cell(tmp_path, "wp", plus_rows, plus_relations)
    monkeypatch.setattr(mod, "HERE", tmp_path)
    monkeypatch.setattr(mod, "header_signs", lambda: [-1, 1])
    if good:
        if mod.transport_identity() != [1, -1]:
            raise AssertionError("the row signs of a signed image are not found")
    else:
        with pytest.raises(RuntimeError):
            mod.transport_identity()
