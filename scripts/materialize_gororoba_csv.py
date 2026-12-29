"""Write gororoba-open's git-ignored data/csv files from its registry records.

Each TOML record under ROOT/registry/data/project_csv names its CSV in
`source_csv`, pins the bytes in `source_sha256` and `source_size_bytes`, and
stores the content as `original_header` plus `rows`. csv.writer reproduces
those bytes in one of the renderings of DIALECTS (LF or CRLF lines, rows
shorter than the header, a first line that is no header); a record whose
source held other quoting, or whose rows changed after its pin, reproduces
none and fails. A CSV is written only when every
record naming it yields identical bytes whose sha256 and size equal the pins;
files are staged in a temporary directory beside the target and renamed, so a
mismatch leaves ROOT/data/csv unchanged. `--only NAME...` limits the run to
CSVs whose file stem equals a NAME; the default covers every record that
carries `rows`. Records are parsed through parallel.ordered_map, in sorted
path order, and a `source_csv` must name a file directly inside data/csv, so
no record writes outside it.

    materialize_gororoba_csv.py ROOT [--only NAME...]
    materialize_gororoba_csv.py --self-test
"""

import argparse
import csv
import hashlib
import io
import sys
import tempfile
import tomllib
from pathlib import Path, PurePosixPath
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))
import parallel  # noqa: E402

REGISTRY = Path("registry/data/project_csv")
CSV_PREFIX = "data/csv/"


# The renderings a record's bytes are compared with, in order: line terminator, trailing empty cells dropped from each
# row (a source whose rows are shorter than the header), and an empty header that stood for no line. A rendering is
# returned only when its sha256 and size equal the record's pins, so the order decides nothing between two matches.
DIALECTS = (("\n", False, False), ("\r\n", False, False), ("\n", True, False), ("\n", True, True))


class MaterializeError(Exception):
    """A record whose rows cannot reproduce its pinned bytes."""


def encode(header: list[str], rows: list[list[str]], terminator: str, *, ragged: bool, headless: bool) -> bytes:
    """header and rows as csv.writer bytes in one dialect of DIALECTS."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator=terminator)
    if header or not headless:
        writer.writerow(header)
    for row in rows:
        cells = list(row)
        while ragged and cells and cells[-1] == "":
            cells.pop()
        writer.writerow(cells)
    return buffer.getvalue().encode("utf-8")


def confined(source: str) -> bool:
    """source names one file directly inside data/csv: no '..', no absolute path, no subdirectory."""
    parts = PurePosixPath(source).parts
    return len(parts) == 3 and parts[:2] == ("data", "csv") and parts[2] not in ("..", ".")


def load(item: tuple[str, tuple[str, ...] | None]) -> dict[str, Any] | None:
    """The [dataset] table of one record when it names a data/csv file the selection keeps."""
    path, only = item
    with open(path, "rb") as handle:
        dataset = tomllib.load(handle).get("dataset")
    if not isinstance(dataset, dict):
        return None
    source = dataset.get("source_csv")
    if not isinstance(source, str) or not source.startswith(CSV_PREFIX):
        return None
    if only is not None and PurePosixPath(source).stem not in only:
        return None
    return dataset


def render(record: dict[str, object], label: str) -> tuple[str, bytes]:
    """The (source_csv, bytes) one record pins, checked against its digest and size."""
    dataset = record.get("dataset")
    if not isinstance(dataset, dict):
        raise MaterializeError(f"{label}: no [dataset] table")
    source = dataset.get("source_csv")
    header = dataset.get("original_header")
    rows = dataset.get("rows")
    sha256 = dataset.get("source_sha256")
    size = dataset.get("source_size_bytes")
    if not isinstance(source, str) or not confined(source):
        raise MaterializeError(f"{label}: source_csv {source!r} is not a file directly under {CSV_PREFIX}")
    if not isinstance(header, list) or not isinstance(rows, list):
        raise MaterializeError(f"{label}: original_header or rows missing")
    if not isinstance(sha256, str) or not isinstance(size, int) or isinstance(size, bool):
        raise MaterializeError(f"{label}: source_sha256 or source_size_bytes missing")
    plain = ""
    for terminator, ragged, headless in DIALECTS:
        data = encode(header, rows, terminator, ragged=ragged, headless=headless)
        digest = hashlib.sha256(data).hexdigest()
        plain = plain or digest
        if digest != sha256:
            continue
        if len(data) != size:
            raise MaterializeError(f"{label}: rows give {len(data)} bytes, pinned {size}")
        return source, data
    raise MaterializeError(f"{label}: rows give sha256 {plain}, pinned {sha256}, in none of {len(DIALECTS)} dialects")


def collect(root: Path, only: list[str] | None) -> dict[str, bytes]:
    """The bytes of every selected CSV, keyed by source_csv, agreeing across records.

    A run reads every selected record before it fails, so its error holds one line for each record that reproduces no
    pinned bytes, lacks its rows or disagrees with an earlier record.
    """
    registry = root / REGISTRY
    if not registry.is_dir():
        raise MaterializeError(f"{registry} is not a directory")
    out: dict[str, bytes] = {}
    owner: dict[str, str] = {}
    failures: list[str] = []
    paths = sorted(registry.rglob("*.toml"))
    selection = tuple(only) if only is not None else None
    datasets = parallel.ordered_map(load, [(str(path), selection) for path in paths])
    for path, dataset in zip(paths, datasets, strict=True):
        if dataset is None:
            continue
        source = dataset["source_csv"]
        record = {"dataset": dataset}
        if "rows" not in dataset:
            if only is None:
                continue
            failures.append(f"{path.name}: record of {source} has no rows")
            continue
        label = path.name
        try:
            source, data = render(record, label)
        except MaterializeError as error:
            failures.append(str(error))
            continue
        if source in out and out[source] != data:
            failures.append(f"{label} and {owner[source]} disagree on {source}")
            continue
        out[source] = data
        owner.setdefault(source, label)
    if only is not None:
        # A name whose record failed above has its own line; a name no record carries gets this one.
        found = {PurePosixPath(dataset["source_csv"]).stem for dataset in datasets if dataset is not None}
        missing = sorted(set(only) - found)
        if missing:
            failures.append(f"no record for {missing}")
    if failures:
        raise MaterializeError("\n".join(failures))
    return out


def write_all(root: Path, files: dict[str, bytes]) -> None:
    """Stage every file in one temporary directory under root/data/csv, then rename."""
    target = root / "data" / "csv"
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target, prefix=".stage-") as tmp:
        staged = []
        for source, data in sorted(files.items()):
            stage = Path(tmp) / Path(source).name
            stage.write_bytes(data)
            staged.append((stage, root / source))
        for stage, dest in staged:
            stage.replace(dest)


def _record(
    source: str,
    header: list[str],
    rows: list[list[str]],
    *,
    sha: str | None = None,
    with_rows: bool = True,
    pinned: bytes | None = None,
) -> str:
    """A record of rows whose pins are those of pinned, or of the plain rendering when pinned is None."""
    data = pinned if pinned is not None else encode(header, rows, "\n", ragged=False, headless=False)
    digest = sha if sha is not None else hashlib.sha256(data).hexdigest()
    lines = [
        "[dataset]",
        f'source_csv = "{source}"',
        f'source_sha256 = "{digest}"',
        f"source_size_bytes = {len(data)}",
        "original_header = [" + ", ".join(f'"{h}"' for h in header) + "]",
    ]
    if with_rows:
        lines.append("rows = [" + ", ".join("[" + ", ".join(f'"{c}"' for c in r) + "]" for r in rows) + "]")
    return "\n".join(lines) + "\n"


def _check(condition: bool, message: object = "self-test check failed") -> None:
    """Fail under python -O as well, where assert statements vanish."""
    if not condition:
        raise AssertionError(message)


def _expect_failure(root: Path, only: list[str] | None, text: str) -> None:
    try:
        collect(root, only)
    except MaterializeError as error:
        if text not in str(error):
            raise AssertionError(f"wrong rejection: {error}") from error
        return
    raise AssertionError(f"accepted a record that must fail ({text})")


def self_test() -> int:
    """Byte-exact output, digest mismatch, missing rows and duplicate disagreement."""
    header = ["", "1", "e1"]
    rows = [["1", "1", "e1"], ["e1", "e1", "-1"]]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        reg = root / REGISTRY
        (reg / "a").mkdir(parents=True)
        (reg / "a" / "r1.toml").write_text(_record("data/csv/t.csv", header, rows))
        (reg / "a" / "r2.toml").write_text(_record("data/csv/t.csv", header, rows))
        (reg / "a" / "r3.toml").write_text(_record("data/csv/u.csv", ["x"], [["y"]]))
        (reg / "a" / "norows.toml").write_text(_record("data/csv/n.csv", ["x"], [["y"]], with_rows=False))
        files = collect(root, None)
        _check(sorted(files) == ["data/csv/t.csv", "data/csv/u.csv"], sorted(files))
        _check(files["data/csv/t.csv"] == b",1,e1\n1,1,e1\ne1,e1,-1\n", files["data/csv/t.csv"])
        only = collect(root, ["u"])
        _check(sorted(only) == ["data/csv/u.csv"])
        write_all(root, files)
        _check((root / "data/csv/t.csv").read_bytes() == files["data/csv/t.csv"])
        _check(sorted(p.name for p in (root / "data/csv").iterdir()) == ["t.csv", "u.csv"])
        _expect_failure(root, ["n"], "no rows")
        _expect_failure(root, ["absent"], "no record for")

        bad = root / "bad"
        (bad / REGISTRY).mkdir(parents=True)
        (bad / REGISTRY / "x.toml").write_text(_record("data/csv/t.csv", header, rows, sha="0" * 64))
        _expect_failure(bad, None, "pinned")
        _check(not (bad / "data").exists())

        escape = root / "escape"
        (escape / REGISTRY).mkdir(parents=True)
        (escape / REGISTRY / "x.toml").write_text(_record("data/csv/../../escaped.csv", header, rows))
        _expect_failure(escape, None, "not a file directly under")
        _check(not (root / "escaped.csv").exists() and not (escape / "escaped.csv").exists())

        sources = {
            # Each source below is reproduced by one entry of DIALECTS alone, in the order of DIALECTS.
            "plain": (["a", "b"], [["1", ""]], b"a,b\n1,\n"),
            "crlf": (header, rows, b",1,e1\r\n1,1,e1\r\ne1,e1,-1\r\n"),
            "blank": ([], [["1", ""], ["2", "3"]], b"\n1\n2,3\n"),
            "ragged": (
                ["a", "b", "c"],
                [["# note", "", ""], ["1", "", "3"], ["4", "5", ""]],
                b"a,b,c\n# note\n1,,3\n4,5\n",
            ),
            "headless": ([], [["# note", ""], ["a", "b"], ["1", "2"]], b"# note\na,b\n1,2\n"),
        }
        dialects = root / "dialects"
        (dialects / REGISTRY).mkdir(parents=True)
        for name, (head, body, pinned) in sources.items():
            (dialects / REGISTRY / f"{name}.toml").write_text(
                _record(f"data/csv/{name}.csv", head, body, pinned=pinned)
            )
        files = collect(dialects, None)
        _check({Path(s).stem: data for s, data in files.items()} == {n: v[2] for n, v in sources.items()}, files)
        for name, dialect in zip(("plain", "crlf", "blank", "headless"), DIALECTS, strict=True):
            head, body, pinned = sources[name]
            matches = [d for d in DIALECTS if encode(head, body, d[0], ragged=d[1], headless=d[2]) == pinned]
            _check(matches == [dialect], (name, matches))
        _expect_failure(dialects, ["plain", "absent"], "no record for")

        late = root / "late"
        (late / REGISTRY).mkdir(parents=True)
        (late / REGISTRY / "a.toml").write_text(_record("data/csv/a.csv", ["x"], [["y"]], pinned=b"x\nz\n"))
        (late / REGISTRY / "b.toml").write_text(_record("data/csv/t.csv", header, rows))
        (late / REGISTRY / "c.toml").write_text(_record("data/csv/t.csv", header, [["z", "z", "z"]]))
        (late / REGISTRY / "d.toml").write_text(_record("data/csv/n.csv", ["x"], [["y"]], with_rows=False))
        try:
            collect(late, ["a", "t", "n"])
        except MaterializeError as error:
            lines = str(error).splitlines()
            _check([line.split(":")[0].split(" ")[0] for line in lines] == ["a.toml", "c.toml", "d.toml"], lines)
        else:
            raise AssertionError("accepted a failing record, a disagreement and a record without rows")
        size = _record("data/csv/b.csv", [], [[]], pinned=b"\n").replace(
            "source_size_bytes = 1", "source_size_bytes = true"
        )
        (late / REGISTRY / "e.toml").write_text(size)
        _expect_failure(late, ["b"], "source_sha256 or source_size_bytes missing")
        try:
            collect(late, ["a", "absent"])
        except MaterializeError as error:
            _check([line.split(":")[0] for line in str(error).splitlines()] == ["a.toml", "no record for ['absent']"])
        else:
            raise AssertionError("accepted a failing record beside a name no record carries")

        many = root / "many"
        (many / REGISTRY).mkdir(parents=True)
        (many / REGISTRY / "good.toml").write_text(_record("data/csv/good.csv", header, rows))
        for name, pinned in (("quoted", b'x\n"y"\n'), ("edited", b"x\nz\n")):
            (many / REGISTRY / f"{name}.toml").write_text(
                _record(f"data/csv/{name}.csv", ["x"], [["y"]], pinned=pinned)
            )
        try:
            collect(many, None)
        except MaterializeError as error:
            _check(sorted(line.split(":")[0] for line in str(error).splitlines()) == ["edited.toml", "quoted.toml"])
        else:
            raise AssertionError("accepted records whose bytes no dialect reproduces")
        _check(collect(many, ["good"]) == {"data/csv/good.csv": b",1,e1\n1,1,e1\ne1,e1,-1\n"})

        dup = root / "dup"
        (dup / REGISTRY).mkdir(parents=True)
        (dup / REGISTRY / "x.toml").write_text(_record("data/csv/t.csv", header, rows))
        (dup / REGISTRY / "y.toml").write_text(_record("data/csv/t.csv", header, [["z", "z", "z"]]))
        _expect_failure(dup, None, "disagree")
    print("materialize_gororoba_csv self-test ok")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", nargs="?", type=Path, help="open_gororoba checkout")
    parser.add_argument("--only", nargs="+", metavar="NAME", help="CSV file stems to write")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.root is None:
        parser.error("ROOT is required")
    try:
        files = collect(args.root, args.only)
        write_all(args.root, files)
    except MaterializeError as error:
        for line in str(error).splitlines():
            print(f"materialize_gororoba_csv: {line}", file=sys.stderr)
        return 1
    for source in sorted(files):
        print(f"wrote {source} ({len(files[source])} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
