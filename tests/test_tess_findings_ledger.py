"""The findings ledger of the TESS search: each row stands in its record, and each results record has a row."""

from __future__ import annotations

import csv
import re
from pathlib import Path

HOME = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
KINDS = {"body", "limit", "method", "instrument", "compute"}
STATUSES = {"holds", "refuted", "undecided", "superseded"}
# a sign counts where no digit, letter or other sign stands before it, so a range and "+-" carry none
NUMBER = r"(?:(?<![\w.+)-])-)?\d[\d,]*\.?\d*"
# a rerun of another record, whose findings stand there
NO_ROW = {"in-grid-forced-scores-rerun-record.md"}


def require(holds: bool) -> None:
    if not holds:
        raise AssertionError


def rows() -> list[dict[str, str]]:
    with (HOME / "findings.tsv").open() as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def wrong(row: dict[str, str]) -> list[str]:
    """What is wrong with a row: a field, a file, or a number that does not stand within three lines of its line."""
    out = [k for k, allowed in (("kind", KINDS), ("status", STATUSES)) if row[k] not in allowed]
    out += [k for k in ("claim", "numbers", "open") if not row[k]]
    record = HOME / row["record"]
    if not record.is_file():
        return [*out, "record"]
    lines, at = record.read_text().split("\n"), int(row["line"])
    if not 1 <= at <= len(lines):
        return [*out, "line"]
    text = "\n".join(lines[max(0, at - 4) : at + 3]).replace("\N{MINUS SIGN}", "-")
    there = {n.rstrip(".,") for n in re.findall(NUMBER, text)}
    out += [n for n in re.findall(NUMBER, row["numbers"]) if n.rstrip(".,") not in there]
    if (row["status"] == "superseded") != (row["superseded_by"] != "-"):
        out.append("superseded_by")
    if row["superseded_by"] != "-" and not (HOME / row["superseded_by"]).is_file():
        out.append("superseding record")
    return out


def test_each_row_stands_in_its_record() -> None:
    require({(r["record"], r["line"]): w for r in rows() if (w := wrong(r))} == {})


def test_a_wrong_number_and_a_missing_record_are_found() -> None:
    row = rows()[0]
    require(wrong({**row, "numbers": "918273.645"}) == ["918273.645"])
    require(wrong({**row, "record": "absent.md"}) == ["record"])
    require(wrong({**row, "line": "999999"}) == ["line"])
    far = next(r for r in rows() if r["record"] == "ab309-ztf-seasons-results.md" and "39.46" in r["numbers"])
    require(wrong({**far, "line": "1"}) != [])
    signed = next(r for r in rows() if "-0.8462" in r["numbers"])
    require(
        wrong(signed) == []
        and wrong({**signed, "numbers": signed["numbers"].replace("-0.8462", "+0.8462")}) == ["0.8462"]
    )
    require(wrong({**row, "status": "superseded", "superseded_by": "-"}) == ["superseded_by"])


def test_each_results_record_has_a_row() -> None:
    named = {p.relative_to(HOME).as_posix() for p in [*HOME.rglob("*results.md"), *HOME.rglob("RESULT*.md")]}
    named |= {p.name for p in HOME.glob("*-record.md")}
    require(named - NO_ROW - {r["record"] for r in rows()} == set())


def test_no_claim_stands_twice() -> None:
    claims = [(r["record"], r["claim"]) for r in rows()]
    require(len(claims) == len(set(claims)))
