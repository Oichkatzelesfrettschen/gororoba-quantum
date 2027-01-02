"""Check and summarize the A_5 exceptional-fiber claim ledger (`ledger.tsv` and `ledger_resolved.tsv`).

The ledger holds one row per claim of the program: every equation computed (a Hilbert-function value, a rank, a
degree), every structural statement (radical, prime, Cohen-Macaulay, a decomposition, a fiber inclusion), every method
claim and every operational finding, with its status after justification and falsification, the evidence that
decides it, and the test that would overturn it. `ledger.tsv` holds the rows whose deciding test is still owed
(survives, open, stalled, boundary) and `ledger_resolved.tsv` every other row, refuted and superseded ones included,
so the record shows what was tried as well as what survives. A row moves with its status and is never deleted;
`--sort` files every row by its status, in id order, and changes no cell.

Columns (tab-separated, first line is the header):

- id: stable key, `A5-` and a number; never reused.
- kind: equation | structure | method | operational.
- fibers: the pairs Y -> Z the claim concerns, comma-separated, or `all`.
- primes: 32003, 32009, 32029, 32057 (the third split prime of A5-560), `5+13` (point counts), `both` (32009 and 32029),
  `char0`, `odd` (every field of characteristic other than 2), or `any` (a statement that names no coefficient field, or
  one over every commutative ring that receives its integers, Z or Z[i], as its claim says).
- claim: the statement, with equations written out.
- status: one of STATUSES below.
- basis: the deciding evidence in words (the measured numbers, the argument).
- evidence: repository-relative paths, `;`-separated, each of which must exist.
- falsifier: the test or observation that would change the status; `none` for a theorem or a closed refutation.
- supersedes: ids this row replaces, `;`-separated, or empty. Every id named here has status `superseded`, and every
  `superseded` row is named by a row that is not itself `superseded`, so the pointer runs from the live successor to
  the row it replaced.
- updated: the date of the last status change (YYYY-MM-DD).

The companion table `incidences.tsv` holds one row per tracked incidence Y -> Z (33 rows) and splits its completion
into five claims, each with a state (done, partial, open, n/a) and the ledger rows that carry it:

- cone: the fiber cone over Q(i) on a retained slice at the retained basepoint.
- identification: the computed presentation is the geometric fiber; where two slices were computed, the map the change
  of slice induces is identified with the computed lift (n/a where one slice decides the cone).
- real_arcs: the two-sided real limit statement at the retained basepoint (every plane of the fiber is the limit of
  kernels along a real arc, every other plane is excluded).
- boundary: the fiber and the real limit set hold at every point of the boundary orbit.
- formal: a proof-assistant certificate of the fiber statement in gororoba-math.

A done cell cites at least one row and only proved or certified rows; a partial cell cites at least one row. A row's
status never decides a cell: the cell's state is assigned by reading what the row covers, and the check enforces only
these negatives.

    $PYTHON docs/evidence/a5-exceptional-fibers/ledger.py [--check] [--summary] [--open] [--incidences] [--sort]
"""

import argparse
import csv
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER = HERE / "ledger.tsv"
RESOLVED = HERE / "ledger_resolved.tsv"
INCIDENCES = HERE / "incidences.tsv"
COLUMNS = [
    "id",
    "kind",
    "fibers",
    "primes",
    "claim",
    "status",
    "basis",
    "evidence",
    "falsifier",
    "supersedes",
    "updated",
]
KINDS = {"equation", "structure", "method", "operational"}
PRIMES = {"5+13", "32003", "32009", "32029", "32057", "both", "char0", "odd", "any"}
STATUSES = {
    "proved": "a complete argument or exact computation decides it over the stated fields",
    "certified": "a lower bound and a matching upper bound decide the value",
    "survives": "consistent with every test that ran; the falsifier names the test still owed",
    "open": "no deciding test yet",
    "refuted": "a measurement or an argument contradicts it",
    "rejected": "dropped on an argument without a measurement",
    "superseded": "replaced by a stronger or cheaper route, named in basis or by a supersedes link",
    "stalled": "a computation that would decide it did not finish; the evidence records the cost",
    "boundary": "outside what the current records can decide; the evidence names the follow-up",
}
# The statuses of a row whose falsifier or deciding test is still outstanding; `ledger.tsv` holds these rows.
OPEN_STATUSES = frozenset({"survives", "open", "stalled", "boundary"})
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RELOCATED = re.compile(r"gororoba-math:rocq/quantum/[A-Za-z0-9_]+\.v")
ID = re.compile(r"^A5-\d{3}$")
CLAIMS = ("cone", "identification", "real_arcs", "boundary", "formal")
INCIDENCE_COLUMNS = ["incidence", "class", *(c for claim in CLAIMS for c in (claim, f"{claim}_rows")), "scope"]
INCIDENCE_CLASSES = frozenset({"8-12", "12-16", "8-16"})
CELL_STATES = ("done", "partial", "open", "n/a")
# A done cell rests only on rows whose deciding test has run.
DONE_STATUSES = frozenset({"proved", "certified"})
INCIDENCE_COUNT = 33


def read_table(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        if reader.fieldnames != COLUMNS:
            raise SystemExit(f"{path.name}: header {reader.fieldnames} differs from {COLUMNS}")
        return list(reader)


def rows() -> list[dict[str, str]]:
    """The rows of both files as one list, in id order."""
    return sorted(read_table(LEDGER) + read_table(RESOLVED), key=lambda row: row["id"])


def check_filing() -> list[str]:
    """Each row that stands in the file of the other statuses."""
    return [
        f"{row['id']}: status {row['status']} stands in {path.name}; run --sort"
        for path in (LEDGER, RESOLVED)
        for row in read_table(path)
        if (row["status"] in OPEN_STATUSES) != (path == LEDGER)
    ]


def sort_files() -> None:
    """File every row by its status, in id order, moving whole lines so that no cell changes.

    An unknown status or a repeated id stops the run with both files unchanged.
    """
    header = "\t".join(COLUMNS)
    lines: dict[str, str] = {}
    for path in (LEDGER, RESOLVED):
        first, *rest = path.read_text(encoding="utf-8").splitlines() or [""]
        if first != header:
            raise SystemExit(f"{path.name}: header differs from {COLUMNS}")
        for line in rest:
            cells = line.split("\t")
            if len(cells) != len(COLUMNS) or cells[5] not in STATUSES:
                raise SystemExit(f"{path.name}: {cells[0]}: wrong cell count or unknown status; no file written")
            if cells[0] in lines:
                raise SystemExit(f"{cells[0]}: id stands twice; keep the edited copy; no file written")
            lines[cells[0]] = line
    ordered = [lines[rid] for rid in sorted(lines)]
    # Both files are written before either is replaced, since a moved row would otherwise be in neither.
    staged = []
    try:
        for path in (LEDGER, RESOLVED):
            kept = [line for line in ordered if (line.split("\t")[5] in OPEN_STATUSES) == (path == LEDGER)]
            temporary = path.with_suffix(".staged")
            staged.append((temporary, path, len(kept)))
            temporary.write_text("".join(f"{line}\n" for line in (header, *kept)), encoding="utf-8")
    except OSError:
        for temporary, _, _ in staged:
            temporary.unlink(missing_ok=True)
        raise
    for temporary, path, count in staged:
        temporary.replace(path)
        print(f"{path.name}: {count} rows")


def check(data: list[dict[str, str]]) -> list[str]:
    problems: list[str] = []
    ids = [r["id"] for r in data]
    for dup in sorted(k for k, v in Counter(ids).items() if v > 1):
        problems.append(f"{dup}: id used more than once")
    known = set(ids)
    status = {r["id"]: r["status"] for r in data}
    for r in data:
        rid = r["id"]
        if not ID.match(rid):
            problems.append(f"{rid}: id is not A5-NNN")
        if r["kind"] not in KINDS:
            problems.append(f"{rid}: kind {r['kind']!r}")
        if r["primes"] not in PRIMES:
            problems.append(f"{rid}: primes {r['primes']!r}")
        if r["status"] not in STATUSES:
            problems.append(f"{rid}: status {r['status']!r}")
        if not r["claim"].strip() or not r["falsifier"].strip():
            problems.append(f"{rid}: empty claim or falsifier")
        if not DATE.match(r["updated"]):
            problems.append(f"{rid}: updated {r['updated']!r}")
        paths = [x.strip() for x in r["evidence"].split(";") if x.strip()]
        if not paths:
            problems.append(f"{rid}: no evidence")
        for path in paths:
            if RELOCATED.fullmatch(path):
                continue  # a source of gororoba-math; the pull-request suite reaches no other repository
            if not (ROOT / path.split("#")[0]).exists():
                problems.append(f"{rid}: evidence {path} does not exist")
        for sup in [x.strip() for x in r["supersedes"].split(";") if x.strip()]:
            if sup not in known:
                problems.append(f"{rid}: supersedes unknown {sup}")
            elif sup == rid:
                problems.append(f"{rid}: supersedes itself")
            elif status[sup] != "superseded":
                problems.append(f"{rid}: supersedes {sup}, whose status is {status[sup]}, not superseded")
    named = {x.strip() for r in data if r["status"] != "superseded" for x in r["supersedes"].split(";") if x.strip()}
    for r in data:
        if r["status"] == "superseded" and r["id"] not in named:
            problems.append(f"{r['id']}: superseded, and no live row names it in supersedes")
    return problems


def incidence_rows() -> list[dict[str, str]]:
    with INCIDENCES.open(newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        if reader.fieldnames != INCIDENCE_COLUMNS:
            raise SystemExit(f"header {reader.fieldnames} differs from {INCIDENCE_COLUMNS}")
        return list(reader)


def check_incidences(table: list[dict[str, str]], data: list[dict[str, str]]) -> list[str]:
    """Problems of the incidence table against the ledger: count, names, states and the rows each cell cites."""
    problems: list[str] = []
    status = {r["id"]: r["status"] for r in data}
    names = [r["incidence"] for r in table]
    if len(table) != INCIDENCE_COUNT:
        problems.append(f"incidences: {len(table)} rows, expected {INCIDENCE_COUNT}")
    for dup in sorted(k for k, v in Counter(names).items() if v > 1):
        problems.append(f"{dup}: incidence listed more than once")
    for r in table:
        name = r["incidence"]
        if r["class"] not in INCIDENCE_CLASSES:
            problems.append(f"{name}: class {r['class']!r}")
        for claim in CLAIMS:
            state = r[claim]
            cited = r[f"{claim}_rows"].split()
            if state not in CELL_STATES:
                problems.append(f"{name}: {claim} state {state!r}")
            for rid in cited:
                if rid not in status:
                    problems.append(f"{name}: {claim} cites unknown row {rid}")
                elif state == "done" and status[rid] not in DONE_STATUSES:
                    problems.append(f"{name}: {claim} is done but cites {rid}, whose status is {status[rid]}")
            if state in ("done", "partial") and not cited:
                problems.append(f"{name}: {claim} is {state} and cites no row")
    return problems


def incidence_counts(table: list[dict[str, str]]) -> dict[str, Counter[str]]:
    return {claim: Counter(r[claim] for r in table) for claim in CLAIMS}


def uncited_directories(data: list[dict[str, str]], directories: list[str]) -> list[str]:
    """The directories, as repository-relative paths, under which no row cites an evidence path."""
    cited = [x.strip() for r in data for x in r["evidence"].split(";") if x.strip()]
    return [d for d in directories if not any(path == d or path.startswith(d + "/") for path in cited)]


def a5_directories() -> list[str]:
    """Every `docs/evidence/a5-*` directory that holds a tracked file; `--check` requires a citing row for each.

    The tracked files come from `git ls-files`, so an ignored or leftover directory does not count; outside a git
    checkout, or on a host with no git executable, every such directory on disk counts.
    """
    try:
        listing = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "docs/evidence/a5-*"], capture_output=True, text=True, check=False
        )
    except FileNotFoundError:
        listing = None
    if listing is not None and listing.returncode == 0:
        return sorted({"/".join(line.split("/")[:3]) for line in listing.stdout.splitlines() if line.count("/") >= 3})
    return sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs" / "evidence").glob("a5-*") if p.is_dir())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--check",
        action="store_true",
        help="validate the ledger and require a citing row for every a5-* evidence directory; exit 1 on any problem",
    )
    ap.add_argument("--summary", action="store_true", help="counts by status and kind")
    ap.add_argument("--incidences", action="store_true", help="counts of incidences.tsv by claim and state")
    ap.add_argument(
        "--open",
        action="store_true",
        help="list all rows with outstanding falsifiers (survives, open, stalled, boundary)",
    )
    ap.add_argument("--sort", action="store_true", help="file every row by its status and write both files")
    a = ap.parse_args()
    if a.sort:
        sort_files()
    data = rows()
    problems = check(data)
    if a.check:
        problems += check_filing()
    if a.check or a.incidences:
        problems += check_incidences(incidence_rows(), data)
    if a.check:
        uncited = uncited_directories(data, a5_directories())
        problems += [f"{d}: no ledger row cites this evidence directory" for d in uncited]
    for line in problems:
        print(line)
    if a.summary or not (a.check or a.open or a.incidences or a.sort):
        print("rows", len(data))
        for status, n in sorted(Counter(r["status"] for r in data).items()):
            print(f"  {status:<10} {n:>4}  {STATUSES[status] if status in STATUSES else ''}")
        print("by kind", dict(sorted(Counter(r["kind"] for r in data).items())))
    if a.incidences:
        counts = incidence_counts(incidence_rows())
        print("incidences", INCIDENCE_COUNT, "| " + " | ".join(CELL_STATES))
        for claim in CLAIMS:
            print(f"  {claim:<15}" + "".join(f" {counts[claim][s]:>8}" for s in CELL_STATES))
    if a.open:
        for r in data:
            if r["status"] in OPEN_STATUSES:
                print(f"{r['id']}\t{r['status']}\t{r['fibers']}\t{r['claim'][:110]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
