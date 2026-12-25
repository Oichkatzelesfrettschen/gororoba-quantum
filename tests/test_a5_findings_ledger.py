"""The A_5 exceptional-fiber claim ledger stays well formed: every row passes `ledger.py`'s check."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

LEDGER_PY = Path(__file__).resolve().parents[1] / "docs/evidence/a5-exceptional-fibers/ledger.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("a5_ledger", LEDGER_PY)
    if spec is None or spec.loader is None:
        raise ImportError(LEDGER_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_ledger_row_passes_the_check() -> None:
    mod = load()
    problems = mod.check(mod.rows()) + mod.check_filing()
    if problems:
        raise AssertionError(problems)


def test_a_row_with_a_missing_evidence_path_or_unknown_status_is_reported() -> None:
    mod = load()
    good = mod.rows()[0]
    bad = dict(good, id="A5-999", status="maybe", evidence="docs/no/such/file.md")
    problems = mod.check([good, bad])
    if not any("status 'maybe'" in p for p in problems) or not any("does not exist" in p for p in problems):
        raise AssertionError(problems)


def test_every_a5_evidence_directory_is_cited_and_an_uncited_one_is_reported() -> None:
    mod = load()
    data = mod.rows()
    directories = mod.a5_directories()
    if len(directories) < 15 or mod.uncited_directories(data, directories):
        raise AssertionError((directories, mod.uncited_directories(data, directories)))
    absent = "docs/evidence/a5-kernel"
    if mod.uncited_directories(data, [*directories, absent]) != [absent]:
        raise AssertionError("a directory that only prefixes cited names passes as cited")


def test_directories_come_from_disk_when_no_git_executable_exists(monkeypatch: pytest.MonkeyPatch) -> None:
    mod = load()
    tracked = mod.a5_directories()

    def missing(*_args: object, **_kwargs: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(mod.subprocess, "run", missing)
    on_disk = mod.a5_directories()
    if not set(tracked) <= set(on_disk):
        raise AssertionError(sorted(set(tracked) - set(on_disk)))


def test_a_supersedes_pointer_runs_from_a_live_successor_to_a_superseded_row() -> None:
    mod = load()
    old = dict(mod.rows()[0], id="A5-901", status="superseded", supersedes="")
    live = dict(old, id="A5-902", status="survives", supersedes="A5-901")
    if mod.check([old, live]):
        raise AssertionError(mod.check([old, live]))
    backward = dict(old, supersedes="A5-902")
    problems = mod.check([backward, live])
    if not any("whose status is survives" in p for p in problems):
        raise AssertionError(problems)
    orphan = mod.check([old])
    if not any("no live row names it" in p for p in orphan):
        raise AssertionError(orphan)
    own = mod.check([dict(old, status="survives", supersedes="A5-901")])
    if not any("supersedes itself" in p for p in own):
        raise AssertionError(own)


def test_registry_binds_the_w8_degree_5_engine_stdout_records() -> None:
    claims = json.loads((LEDGER_PY.parent / "claims_resolved.json").read_text())
    cells = {
        (f["fiber"], f["prime"]): next(g for g in f["degrees"] if g["d"] == 5)
        for f in claims["fibers"]
        if f["fiber"].startswith("W8")
    }
    if len(cells) != 4:
        raise AssertionError(sorted(cells))
    for key, cell in cells.items():
        if cell["status"] != "certified" or cell["k2_count"] != 4116:
            raise AssertionError((key, cell["status"], cell["k2_count"]))
    sources = {lb["source"] for (fiber, _), cell in cells.items() if fiber == "W8 -> N-" for lb in cell["lower_bounds"]}
    if not sources or not all(s.startswith("w8-n16-azure/") and s.endswith(".out") for s in sources):
        raise AssertionError(sources)


def test_check_exits_nonzero_and_names_a_directory_whose_rows_are_removed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = load()
    target = "docs/evidence/a5-quantum-contracts"
    kept = [row for row in mod.rows() if target + "/" not in row["evidence"]]
    if len(kept) == len(mod.rows()):
        raise AssertionError("no row cites the target directory")
    monkeypatch.setattr(mod, "rows", lambda: kept)
    monkeypatch.setattr(mod, "check", lambda _rows: [])
    monkeypatch.setattr(sys, "argv", ["ledger.py", "--check"])
    if mod.main() == 0:
        raise AssertionError("ledger.py --check passed with an uncited directory")
    if f"{target}: no ledger row cites this evidence directory" not in capsys.readouterr().out:
        raise AssertionError("the uncited directory is not named")


def test_open_lists_rows_with_an_outstanding_falsifier_and_no_decided_row(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    mod = load()
    base = mod.rows()[0]
    data = [
        dict(base, id=f"A5-9{i:02d}", status=status, supersedes="") for i, status in enumerate(sorted(mod.STATUSES))
    ]
    monkeypatch.setattr(mod, "rows", lambda: data)
    monkeypatch.setattr(mod, "check", lambda _rows: [])
    monkeypatch.setattr(sys, "argv", ["ledger.py", "--open"])
    if mod.main() != 0:
        raise AssertionError("ledger.py --open exited nonzero")
    listed = {line.split("\t")[1] for line in capsys.readouterr().out.splitlines() if line}
    if listed != {"survives", "open", "stalled", "boundary"} or listed != mod.OPEN_STATUSES:
        raise AssertionError(listed)
    if {"proved", "refuted", "certified", "rejected", "superseded"} & listed:
        raise AssertionError(listed)


def test_the_incidence_table_passes_and_a_done_cell_on_an_open_row_is_reported() -> None:
    mod = load()
    data = mod.rows()
    table = mod.incidence_rows()
    problems = mod.check_incidences(table, data)
    if problems:
        raise AssertionError(problems)
    survives = next(r["id"] for r in data if r["status"] == "survives")
    bad = dict(table[0], real_arcs="done", real_arcs_rows=survives)
    problems = mod.check_incidences([bad, *table[1:]], data)
    if not any(f"cites {survives}, whose status is survives" in p for p in problems):
        raise AssertionError(problems)
    unknown = dict(table[0], cone_rows="A5-999")
    problems = mod.check_incidences([unknown, *table[1:]], data)
    if not any("unknown row A5-999" in p for p in problems):
        raise AssertionError(problems)
    empty = dict(table[0], boundary="partial", boundary_rows="")
    problems = mod.check_incidences([empty, *table[1:]], data)
    if not any("partial and cites no row" in p for p in problems):
        raise AssertionError(problems)
    if not any("32 rows" in p for p in mod.check_incidences(table[1:], data)):
        raise AssertionError("a table missing an incidence passes")


def _pair(mod: ModuleType, directory: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Two copied ledger files that the module reads and writes in place of the tracked ones."""
    for name in ("LEDGER", "RESOLVED"):
        copy = directory / getattr(mod, name).name
        copy.write_bytes(getattr(mod, name).read_bytes())
        monkeypatch.setattr(mod, name, copy)
    return {path.name: path.read_text(encoding="utf-8") for path in (mod.LEDGER, mod.RESOLVED)}


def test_a_row_whose_status_changed_is_reported_and_sort_moves_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = load()
    before = _pair(mod, tmp_path, monkeypatch)
    mod.sort_files()
    if {path.name: path.read_text(encoding="utf-8") for path in (mod.LEDGER, mod.RESOLVED)} != before:
        raise AssertionError("--sort changes the tracked files, so they are not in canonical order")
    line = next(line for line in before["ledger.tsv"].splitlines() if "\tsurvives\t" in line)
    decided = line.replace("\tsurvives\t", "\tproved\t")
    mod.LEDGER.write_text(before["ledger.tsv"].replace(line, decided), encoding="utf-8")
    rid = line.split("\t")[0]
    if mod.check_filing() != [f"{rid}: status proved stands in ledger.tsv; run --sort"]:
        raise AssertionError(mod.check_filing())
    mod.sort_files()
    if mod.check_filing() or decided not in mod.RESOLVED.read_text(encoding="utf-8").splitlines():
        raise AssertionError(f"{rid} did not move to the resolved file")
    if any(tmp_path.glob("*.staged")):
        raise AssertionError("a staged file remains")


@pytest.mark.parametrize("fault", ["status", "duplicate"])
def test_sort_refuses_an_unknown_status_and_a_repeated_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    mod = load()
    before = _pair(mod, tmp_path, monkeypatch)["ledger.tsv"]
    line = next(line for line in before.splitlines() if "\tsurvives\t" in line)
    if fault == "status":
        mod.LEDGER.write_text(before.replace(line, line.replace("\tsurvives\t", "\tmaybe\t")), encoding="utf-8")
    else:
        with mod.RESOLVED.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    held = [path.read_bytes() for path in (mod.LEDGER, mod.RESOLVED)]
    with pytest.raises(SystemExit, match="no file written"):
        mod.sort_files()
    if [path.read_bytes() for path in (mod.LEDGER, mod.RESOLVED)] != held:
        raise AssertionError("a refused sort wrote a file")


def test_sort_refuses_an_empty_file_and_clears_its_staged_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = load()
    _pair(mod, tmp_path, monkeypatch)
    (tmp_path / "ledger_resolved.staged").mkdir()
    with pytest.raises(OSError, match=r"ledger_resolved\.staged"):
        mod.sort_files()
    if (tmp_path / "ledger.staged").exists():
        raise AssertionError("a failed write leaves a staged file")
    (tmp_path / "ledger_resolved.staged").rmdir()
    mod.RESOLVED.write_text("", encoding="utf-8")
    with pytest.raises(SystemExit, match="header differs"):
        mod.sort_files()
