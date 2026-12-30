"""Write gororoba-open's git-ignored data/csv files from its registry records.

Each TOML record under ROOT/registry/data/project_csv names its CSV in
`source_csv`, pins the bytes in `source_sha256` and `source_size_bytes`, and
stores the content as `original_header` plus `rows`. Those bytes are
reproduced by one of the renderings of DIALECTS (LF or CRLF lines, rows
shorter than the header, a first line that is no header, quotes around each
cell that holds a space, a line of one cell that begins with "#" as it
stands); a record whose source held other quoting, or whose rows changed
after its pin, reproduces none and fails. A CSV is written only when every
record naming it yields identical bytes whose sha256 and size equal the pins;
files are staged in a temporary directory inside the target, at the path each
holds below data/csv, and renamed, so a mismatch leaves ROOT/data/csv
unchanged. `--only NAME...` limits the run to
CSVs whose file stem equals a NAME; the default covers every record that
carries `rows`. Records are parsed through parallel.ordered_map, in sorted
path order. A `source_csv` names a file below data/csv through components
of letters, digits, `.`, `_` and `-` that begin with a letter or digit, and
a component of that path that is a symbolic link or no directory ends the run
before a write, so no record writes outside data/csv.

    materialize_gororoba_csv.py ROOT [--only NAME...]
    materialize_gororoba_csv.py --self-test
"""

import argparse
import csv
import hashlib
import io
import json
import re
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
# row (a source whose rows are shorter than the header), an empty header that stood for no line, quotes around
# each cell that holds a space, beside the cells csv.writer quotes, and a line of one cell that begins with "#" written
# without quoting. A rendering is returned only when its sha256 and
# size equal the record's pins, so the order decides nothing between two matches.
DIALECTS = (
    ("\n", False, False, False, False),
    ("\r\n", False, False, False, False),
    ("\n", True, False, False, False),
    ("\n", True, True, False, False),
    ("\n", False, False, True, False),
    ("\n", True, False, False, True),
)

# One component of a source_csv below data/csv. A leading letter or digit excludes ".", ".." and the staging
# directory; the class excludes a separator, a backslash, a control character and a space.
COMPONENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")


class MaterializeError(Exception):
    """A record whose rows cannot reproduce its pinned bytes."""


def encode(
    header: list[str],
    rows: list[list[str]],
    terminator: str,
    *,
    ragged: bool,
    headless: bool,
    spaced: bool = False,
    comments: bool = False,
) -> bytes:
    """header and rows as the bytes of one dialect of DIALECTS: csv.writer's, but for a comment line it leaves whole."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator=terminator)

    def emit(cells: list[str]) -> None:
        if comments and len(cells) == 1 and cells[0].startswith("#"):
            buffer.write(cells[0] + terminator)
            return
        if not spaced or not any(" " in cell for cell in cells):
            writer.writerow(cells)
            return
        # csv.writer quotes a cell that holds the delimiter, a quote or a line break; a space joins that set here.
        quoted = [
            '"' + cell.replace('"', '""') + '"' if any(mark in cell for mark in ' ,"\r\n') else cell for cell in cells
        ]
        buffer.write(",".join(quoted) + terminator)

    if header or not headless:
        emit(header)
    for row in rows:
        cells = list(row)
        while ragged and cells and cells[-1] == "":
            cells.pop()
        emit(cells)
    return buffer.getvalue().encode("utf-8")


def confined(source: str) -> bool:
    """source names one file below data/csv by its spelling alone: every component fits COMPONENT."""
    parts = source.split("/")
    return len(parts) >= 3 and parts[:2] == ["data", "csv"] and all(COMPONENT.match(part) for part in parts[2:])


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
        raise MaterializeError(f"{label}: source_csv {source!r} is not a file below {CSV_PREFIX}")
    if not isinstance(header, list) or not isinstance(rows, list):
        raise MaterializeError(f"{label}: original_header or rows missing")
    if not isinstance(sha256, str) or not isinstance(size, int) or isinstance(size, bool):
        raise MaterializeError(f"{label}: source_sha256 or source_size_bytes missing")
    plain = ""
    for terminator, ragged, headless, spaced, comments in DIALECTS:
        data = encode(header, rows, terminator, ragged=ragged, headless=headless, spaced=spaced, comments=comments)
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


def blocked(root: Path, source: str) -> str | None:
    """Why the path of source under root cannot take a file: the first component that is a link or the wrong kind."""
    parts = source.split("/")
    current = root
    for index, part in enumerate(parts):
        current = current / part
        final = index == len(parts) - 1
        if current.is_symlink():
            return f"{source}: {'/'.join(parts[: index + 1])} is a symbolic link"
        if not current.exists():
            return None
        if final and not current.is_file():
            return f"{source}: the path holds something other than a file"
        if not final and not current.is_dir():
            return f"{source}: {'/'.join(parts[: index + 1])} is not a directory"
    return None


def write_all(root: Path, files: dict[str, bytes]) -> None:
    """Stage every file under one temporary directory of root/data/csv at its own relative path, then rename.

    Every destination is checked before the first write, and a subdirectory of data/csv is created after every file
    is staged; a run with no file creates nothing, and a key that confined() refuses ends the run. A second process
    that replaces a directory of this checkout with a link between the check and a rename is outside what this guards.
    """
    if not files:
        return
    refusals = [f"{source!r} is not a file below {CSV_PREFIX}" for source in sorted(files) if not confined(source)]
    refusals += [
        f"{source!r} is a file and a directory of {other!r}"
        for source in sorted(files)
        for other in sorted(files)
        if other.startswith(source + "/")
    ]
    refusals += [reason for reason in (blocked(root, source) for source in sorted(files)) if reason]
    if refusals:
        raise MaterializeError("\n".join(refusals))
    target = root / "data" / "csv"
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target, prefix=".stage-") as tmp:
        staged = []
        for source, data in sorted(files.items()):
            stage = Path(tmp).joinpath(*source.split("/")[2:])
            stage.parent.mkdir(parents=True, exist_ok=True)
            stage.write_bytes(data)
            staged.append((stage, root / source))
        for stage, dest in staged:
            dest.parent.mkdir(parents=True, exist_ok=True)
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

    def toml(value: object) -> str:
        # TOML reads a JSON string but for two forms: it refuses a surrogate pair and a raw DEL.
        return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")

    lines = [
        "[dataset]",
        f'source_csv = "{source}"',
        f'source_sha256 = "{digest}"',
        f"source_size_bytes = {len(data)}",
        f"original_header = {toml(header)}",
    ]
    if with_rows:
        lines.append(f"rows = {toml(rows)}")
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
        _expect_failure(escape, None, "not a file below")
        _check(not (root / "escaped.csv").exists() and not (escape / "escaped.csv").exists())
        for source, admitted in (
            ("data/csv/t.csv", True),
            ("data/csv/a/t.csv", True),
            ("data/csv/a/b/t.csv", True),
            ("data/csv", False),
            ("data/csv/", False),
            ("data/csv//t.csv", False),
            ("data/csv/./t.csv", False),
            ("data/csv/a/../t.csv", False),
            ("data/csv/a/../../t.csv", False),
            ("/data/csv/t.csv", False),
            ("data/csvx/t.csv", False),
            ("data/csv/a\\t.csv", False),
            ("data/csv/a\nb.csv", False),
            ("data/csv/a\x00.csv", False),
            ("data/csv/a b.csv", False),
            ("data/csv/.stage-x/t.csv", False),
            ("data/csv/-t.csv", False),
            ("data/csv/t.csv\n", False),
        ):
            _check(confined(source) is admitted, (source, admitted))

        # Two files of one name in two subdirectories keep their own bytes, and an earlier file is replaced.
        nested = root / "nested"
        (nested / REGISTRY).mkdir(parents=True)
        (nested / REGISTRY / "a.toml").write_text(_record("data/csv/a/x.csv", ["x"], [["a"]]))
        (nested / REGISTRY / "b.toml").write_text(_record("data/csv/b/x.csv", ["x"], [["b"]]))
        (nested / REGISTRY / "c.toml").write_text(_record("data/csv/a/deep/y.csv", ["x"], [["c"]]))
        (nested / "data/csv/a").mkdir(parents=True)
        (nested / "data/csv/a/x.csv").write_bytes(b"old\n")
        files = collect(nested, None)
        write_all(nested, files)
        written = {str(p.relative_to(nested)): p.read_bytes() for p in (nested / "data/csv").rglob("*") if p.is_file()}
        _check(
            written
            == {"data/csv/a/x.csv": b"x\na\n", "data/csv/b/x.csv": b"x\nb\n", "data/csv/a/deep/y.csv": b"x\nc\n"},
            written,
        )

        # A link or a file where a directory belongs ends the run before any write, inside data/csv and outside.
        outside = root / "outside"
        outside.mkdir()
        for name, plant in (
            ("link", lambda base: (base / "data/csv/a").symlink_to(outside, target_is_directory=True)),
            ("file", lambda base: (base / "data/csv/a").write_bytes(b"kept\n")),
            ("directory", lambda base: (base / "data/csv/a/x.csv").mkdir(parents=True)),
            (
                "final",
                lambda base: ((base / "data/csv/b").mkdir(), (base / "data/csv/b/x.csv").symlink_to(outside / "x")),
            ),
            ("top", lambda base: ((base / "data/csv").rmdir(), (base / "data/csv").symlink_to(outside))),
        ):
            base = root / f"refuse-{name}"
            (base / "data/csv").mkdir(parents=True)
            plant(base)
            before = sorted(str(p.relative_to(base)) for p in base.rglob("*"))
            try:
                write_all(base, files)
            except MaterializeError as error:
                _check(
                    any(why in str(error) for why in ("symbolic link", "not a directory", "other than a file")), error
                )
            else:
                raise AssertionError(f"wrote through a {name}")
            _check(sorted(str(p.relative_to(base)) for p in base.rglob("*")) == before, name)
            _check(list(outside.iterdir()) == [], name)

        # A key that confined() refuses ends the run before a write, whoever calls.
        direct = root / "direct"
        direct.mkdir()
        for source in ("data/csv/../../escaped.csv", str(outside / "absolute.csv"), "data/csv/ok.csv\n"):
            try:
                write_all(direct, {"data/csv/ok.csv": b"x\n", source: b"y\n"})
            except MaterializeError as error:
                _check("not a file below" in str(error), error)
            else:
                raise AssertionError(f"wrote {source!r}")
            _check(list(direct.iterdir()) == [] and list(outside.iterdir()) == [], source)

        try:
            write_all(direct, {"data/csv/a": b"x\n", "data/csv/a/x.csv": b"y\n"})
        except MaterializeError as error:
            _check("a file and a directory" in str(error), error)
        else:
            raise AssertionError("wrote a path as a file and as a directory")
        _check(list(direct.iterdir()) == [])

        # A run with no file creates no directory, through a link or otherwise.
        empty = root / "empty"
        empty.mkdir()
        (empty / "data").symlink_to(outside, target_is_directory=True)
        write_all(empty, {})
        _check(list(outside.iterdir()) == [])

        # A record that reproduces no pinned bytes leaves no subdirectory behind.
        (nested / REGISTRY / "d.toml").write_text(_record("data/csv/new/z.csv", ["x"], [["y"]], sha="0" * 64))
        _expect_failure(nested, None, "pinned")
        _check(not (nested / "data/csv/new").exists())

        sources = {
            # Each source below is reproduced by one entry of DIALECTS, in the order of DIALECTS; "ragged" by the third.
            "plain": (["a", "b"], [["1", ""]], b"a,b\n1,\n"),
            "crlf": (header, rows, b",1,e1\r\n1,1,e1\r\ne1,e1,-1\r\n"),
            "blank": ([], [["1", ""], ["2", "3"]], b"\n1\n2,3\n"),
            "ragged": (
                ["a", "b", "c"],
                [["# note", "", ""], ["1", "", "3"], ["4", "5", ""]],
                b"a,b,c\n# note\n1,,3\n4,5\n",
            ),
            "headless": ([], [["# note", ""], ["a", "b"], ["1", "2"]], b"# note\na,b\n1,2\n"),
            "spaced": (
                ["a", "b c"],
                [["1", "x y"], ["p,q", "r s"], ['# "z"']],
                b'a,"b c"\n1,"x y"\n"p,q","r s"\n"# ""z"""\n',
            ),
            # Cells that a record can hold only in one escaped or one raw form.
            "characters": (["a"], [["\U00010000"], ["\x7f"], ["\\"]], "a\n\U00010000\n\x7f\n\\\n".encode()),
            # A comment line keeps its quote marks; a comment row of two cells and other text are quoted.
            "comments": (
                ['# a "b"'],
                [['# c "d", e', ""], ['# f "g"', "1"], ['h "i"', ""], [' # "j"', ""]],
                b'# a "b"\n# c "d", e\n"# f ""g""",1\n"h ""i"""\n" # ""j"""\n',
            ),
        }
        dialects = root / "dialects"
        (dialects / REGISTRY).mkdir(parents=True)
        for name, (head, body, pinned) in sources.items():
            (dialects / REGISTRY / f"{name}.toml").write_text(
                _record(f"data/csv/{name}.csv", head, body, pinned=pinned)
            )
        files = collect(dialects, None)
        _check({Path(s).stem: data for s, data in files.items()} == {n: v[2] for n, v in sources.items()}, files)
        for name, dialect in zip(("plain", "crlf", "blank", "headless", "spaced", "comments"), DIALECTS, strict=True):
            head, body, pinned = sources[name]
            matches = [
                d
                for d in DIALECTS
                if encode(head, body, d[0], ragged=d[1], headless=d[2], spaced=d[3], comments=d[4]) == pinned
            ]
            # Without a space in any cell the spaced rendering is the plain one, and without a comment line that holds a
            # quote, a comma or a line break the comments rendering is the ragged one.
            expected = [dialect, *{"plain": DIALECTS[4:5], "blank": DIALECTS[5:]}.get(name, ())]
            _check(matches == expected, (name, matches))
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
