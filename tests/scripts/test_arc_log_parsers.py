"""The arc log parsers refuse truncated input and keep the values of every retained input.

The expected digests are sha256 of the parsed values that the parsers of commit e0fb705a1, which skip unmatched text,
give on the retained files.
"""

from __future__ import annotations

import hashlib
import importlib.util
import re
import sys
from pathlib import Path
from typing import Any

import pytest

A5 = Path(__file__).resolve().parents[2] / "docs" / "evidence" / "a5-exceptional-fibers"
sys.path.insert(0, str(A5 / "arcs-x"))

import xarc_certify as C  # noqa: E402
import xarc_common as K  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("arcs_num", A5 / "structure" / "arcs-iso-w8" / "arcs_num.py")
if _SPEC is None or _SPEC.loader is None:
    raise ImportError("arcs_num.py cannot be loaded")
N = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = N
_SPEC.loader.exec_module(N)

SLICES = {
    ("iso", 32009): "69d19a99df7f4e7810d6ff1b05836f101411c35d3474c864652abe5b3df12070",
    ("iso", 32029): "05d4d5434df505bd62233445e52f9e85c945d7d928be9003d44d800c3c0f2ab7",
    ("w8", 32009): "cb11d1e86074a1e5470489ed61f0fba848348328261164214e2a3395618fcf8f",
    ("w8", 32029): "3e7e74f4e2bb50f22bb80c453f4b40debf4bc457b40b0ff25dfdfa5a769c55e3",
}
LOGS = {
    (32009, "xp-nm"): "76828568308ccc368b44eaabc2e3a9710277bb00c7cb076236a2b79bbd475410",
    (32009, "xm-np"): "623d1e8309904d1f8ef628a35c9d88e6e818cdd58320af857700270debd37991",
    (32029, "xp-nm"): "698ae7a88d43c504433ee4d218cc19e2fe4beaad51615cb5c5af042826d77a42",
    (32029, "xm-np"): "5bedb8aed9f104cb2be755b577f952b5932e82d67fd3e28928a64e99835133a2",
}


def _check(condition: bool) -> None:
    if not condition:
        raise AssertionError


def _digest(value: object) -> str:
    return hashlib.sha256(repr(value).encode()).hexdigest()


def _log(prime: int, slug: str) -> str:
    return (K.prime_dir("logs", prime) / f"{slug}_limit.log").read_text()


@pytest.mark.parametrize("text", ["a*b+", "a*b^", "a*b-", "a*b*", "a*", "a+-b", "a**b", "+"])
def test_polynomial_parser_refuses_a_truncated_term(text: str) -> None:
    with pytest.raises(ValueError, match="not a term"):
        N.parse(text, ["a", "b"], 32009)


@pytest.mark.parametrize("rel", sorted(N.INPUT_SHA256))
def test_slice_input_cut_at_a_term_boundary_is_refused(
    rel: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = (N.ROOT / rel).read_text()
    cut = max(text.rstrip().rfind("+"), text.rstrip().rfind("-"))
    short = text[:cut]
    if not rel.endswith(".sing"):
        # Without the digest the shorter list parses: its last entry is a well-formed polynomial.
        last = N.ideal_list(short)[-1]
        names = sorted(set(re.findall(r"[A-Za-z]\w*(?:\(\d+\))?", last)))
        _check(len(N.parse(last, names, 32009)) > 0)
    target = tmp_path / rel
    target.parent.mkdir(parents=True)
    target.write_text(short)
    monkeypatch.setattr(N, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="differs from its pinned bytes"):
        N.retained(target)
    target.write_text(text)
    _check(N.retained(target) == text)


def test_slice_input_without_a_pinned_digest_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "list.txt").write_text("y(1)^2")
    monkeypatch.setattr(N, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="has no pinned digest"):
        N.retained(tmp_path / "list.txt")


def test_every_slice_reads_its_inputs_through_the_digest_check(monkeypatch: pytest.MonkeyPatch) -> None:
    checked: list[Path] = []
    opened: list[Path] = []
    real, path_open = N.retained, Path.open

    def spy(path: Path) -> str:
        checked.append(path)
        return real(path)

    def count(self: Path, *args: Any, **kwargs: Any) -> Any:
        opened.append(self)
        return path_open(self, *args, **kwargs)

    def refuse(*args: object, **kwargs: object) -> None:
        pytest.fail(f"unchecked open of {args[0]}")

    monkeypatch.setattr(N, "retained", spy)
    # Path.read_text and Path.read_bytes go through Path.open; the module-level name shadows the builtin open.
    monkeypatch.setattr(Path, "open", count)
    monkeypatch.setattr(N, "open", refuse, raising=False)
    for fiber, prime in SLICES:
        N.Slice(fiber, prime)
    # Each file opened is the one read of a digest check, and the checks cover the table.
    _check(opened == checked)
    _check(sorted({p.relative_to(N.ROOT).as_posix() for p in checked}) == sorted(N.INPUT_SHA256))


def test_a_link_or_parent_step_to_another_pinned_input_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    quotient, relation = sorted(N.INPUT_SHA256)[0], next(r for r in sorted(N.INPUT_SHA256) if r.endswith("w8_k2.rel"))
    for rel in (quotient, relation):
        (tmp_path / rel).parent.mkdir(parents=True)
    (tmp_path / relation).write_bytes((N.ROOT / relation).read_bytes())
    (tmp_path / quotient).symlink_to(tmp_path / relation)
    monkeypatch.setattr(N, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="differs from its pinned bytes"):
        N.retained(tmp_path / quotient)
    with pytest.raises(ValueError, match="has no pinned digest"):
        N.retained((tmp_path / quotient).parent / ".." / ".." / Path(relation).relative_to(Path(quotient).parents[2]))


@pytest.mark.parametrize("fiber,prime", SLICES)
def test_retained_slice_inputs_keep_their_parsed_values(fiber: str, prime: int) -> None:
    s = N.Slice(fiber, prime)
    _check(_digest((s.vars, s.J, s.G, s.eps, s.K2, sorted(s.tests.items()))) == SLICES[fiber, prime])


@pytest.mark.parametrize("prime,slug", LOGS)
def test_retained_limit_logs_keep_their_parsed_values(prime: int, slug: str) -> None:
    out = C.parse_limit_text(_log(prime, slug))
    _check(_digest([(j, [str(e) for e in out[j]]) for j in sorted(out)]) == LOGS[prime, slug])


@pytest.mark.parametrize("prime,slug", LOGS)
def test_limit_log_cut_at_a_term_boundary_is_refused(prime: int, slug: str) -> None:
    text = _log(prime, slug)
    cut = text[: max(text.rfind("+"), text.rfind("-"))]
    with pytest.raises(ValueError, match="newline"):
        C.parse_limit_text(cut)


@pytest.mark.parametrize("tail", ["+", "-", "*", "^", "+W*", "+W^"])
def test_limit_log_term_line_must_match_whole(tail: str) -> None:
    text = _log(32009, "xp-nm").removesuffix("\n") + tail + "\n"
    with pytest.raises(ValueError, match="not a coefficient"):
        C.parse_limit_text(text)


@pytest.mark.parametrize("prime,slug", LOGS)
def test_limit_log_cut_after_a_whole_line_is_refused(prime: int, slug: str) -> None:
    text = _log(prime, slug)
    with pytest.raises(ValueError, match="incomplete"):
        C.parse_limit_text(text[: text.rstrip("\n").rfind("\n") + 1])


def test_limit_log_coefficients_come_once_and_in_order() -> None:
    text = _log(32009, "xp-nm")
    lines = text.split("\n")
    first = next(k for k, line in enumerate(lines) if line.lstrip().startswith("s^ 3 :"))
    for bad, message in (("s^ 0 :", "out of order"), ("s^ 9 :", "not a coefficient")):
        changed = [line.replace("s^ 3 :", bad) if k == first else line for k, line in enumerate(lines)]
        with pytest.raises(ValueError, match=message):
            C.parse_limit_text("\n".join(changed))
    head = next(k for k, line in enumerate(lines) if C.LIMIT_HEAD.fullmatch(line))
    with pytest.raises(ValueError, match="repeats the block"):
        C.parse_limit_text(text + "\n".join(lines[head : head + 5]) + "\n")


@pytest.mark.parametrize("ending", ["\r\n", "\x0c\n", " 08\n"])
def test_limit_log_refuses_a_foreign_line_ending_or_a_padded_integer(ending: str) -> None:
    text = _log(32009, "xp-nm").removesuffix("\n")
    changed = text + ending if ending != " 08\n" else text[: text.rfind(":") + 1] + ending
    with pytest.raises(ValueError, match="not a coefficient"):
        C.parse_limit_text(changed)


def test_limit_log_blocks_come_in_order_after_the_preamble() -> None:
    text = _log(32009, "xp-nm")
    lines = text.split("\n")
    heads = [k for k, line in enumerate(lines) if C.LIMIT_HEAD.fullmatch(line)]
    _check(len(heads) == 3)
    swapped = lines[: heads[0]] + lines[heads[1] : heads[2]] + lines[heads[0] : heads[1]] + lines[heads[2] :]
    _check(sorted(swapped) == sorted(lines))
    with pytest.raises(ValueError, match="out of order"):
        C.parse_limit_text("\n".join(swapped))
    with pytest.raises(ValueError, match="precedes the first block"):
        C.parse_limit_text(lines[heads[0] + 1] + "\n" + text)
