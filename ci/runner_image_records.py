"""The records written in the runner image (ci/runner_image.sh), bound to that image and its pins.

A fitted float byte-replays only under the arithmetic that wrote it: the
libm, Python build, numpy, scipy and OpenBLAS of ci/runner-image/Containerfile
and ci/install_pins.sh. ci/runner_image_records.json binds each such record's
sha256 to the digest of IMAGE_INPUTS (the image, the installer, the script
that runs the producer and the gate environment it runs under), of
ARITHMETIC_PINS (the pinned distributions a producer imports, or that an
imported one loads and computes with) and of LEDGER_ARITHMETIC, the kernel, thread and loader variables every record of
the ledger was written under; ``check`` (a pr gate)
fails once any of them or a record changes, naming the records to rewrite
through ci/runner_image.sh, before their replay gates report float
differences.

A pin enters the digest only when it can change a computed byte. The set is
derived from the producers the ledger records: the third-party imports of
every script a replay gate that declares a bound record runs, followed through
the repository modules it imports, are numpy, scipy, sympy, mpmath, qiskit,
qiskit-aer, qiskit-ibm-runtime, perceval-quandela, exqalibur and rustworkx;
importing those loads python-flint (sympy selects it for integer and rational
arithmetic), samplomatic, qiskit-mitigation and ibm-quantum-schemas
(qiskit-ibm-runtime builds on them), so they enter too. mpmath is pinned in
ci/install_pins.sh, an input of the digest. The lint, type and test tools
(ruff, mypy, pytest, pytest-xdist, threadpoolctl), the validation library
pydantic, mcp, matplotlib and the semidefinite solvers (cvxpy, clarabel)
compute no recorded value for a producer, and a tool pin cannot change a
replayed byte, so bumping one leaves the digest, and the ledger, in place. A
new pin that a producer imports for arithmetic joins ARITHMETIC_PINS in the
change that adds the import.

``"$PYTHON" ci/runner_image_records.py write COMMAND...`` runs COMMAND
under LEDGER_ARITHMETIC through ci/runner_image.sh over an overlay of the tree, copies back every
file the command wrote there and appends a receipt (path, sha256, image
digest) for each to RECEIPTS.
``"$PYTHON" ci/runner_image_records.py add PATH...`` binds records under the
current digest and refuses a path whose bytes carry no receipt for it, so a
record written by a host interpreter, whose libm and Python build differ from
the runner's, never enters the ledger. Once the digest moves, ``add`` accepts
only a set of paths that covers every bound record, so the ledger advances
to the new image in one step after all of them are rewritten. ``check``
verifies the ledger and the replay declarations of ci/gates.json; ``id``
prints the current digest. ``changed BASE`` (the spelling job of pr.yml) reads from
git alone the records whose bytes, declaration or binding differ from BASE, so a
pull request that leaves a float record unbound fails on that pull request.

A gate of either manifest (ci/manifest.py) that byte-compares a retained record names it in its ``replays``
list. ``replay_problems`` requires each gate whose command compares a record
through ``ci/replay_check.py RETAINED``, ``| cmp - FILE`` or ``--out FILE``
beside ``--check`` or ``--replay`` to declare that record, each declared
record (each file of a declared directory) to be bound in this ledger, to
be JSON holding no float, or to carry a reason under the ledger's ``exempt``
map, and each bound record to be declared by some gate. A float record outside the ledger escapes the image
rebinding that keeps its replay exact, and a bound record no gate replays
forces rewrites that verify nothing.
"""

from __future__ import annotations

import bisect
import hashlib
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import manifest
import pins

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "ci" / "runner_image_records.json"
SCHEMA = "runner-image-records-v1"
# Receipts live beside the image and its pin venvs, outside every checkout, so a worktree's removal keeps them.
RECEIPTS = (
    Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    / "gororoba-quantum"
    / "runner-image"
    / "receipts.jsonl"
)
IMAGE_INPUTS = (
    "ci/runner-image/Containerfile",
    "ci/install_pins.sh",
    "ci/runner_image.sh",
    "ci/gate_env.py",
)
# The pinned distributions whose version can change a byte a ledger record holds, by normalized name; the module
# docstring derives the set. They are read from requirements.txt and ci/requirements-ci.txt.
ARITHMETIC_PINS = (
    "exqalibur",
    "ibm-quantum-schemas",
    "numpy",
    "perceval-quandela",
    "python-flint",
    "qiskit",
    "qiskit-aer",
    "qiskit-ibm-runtime",
    "qiskit-mitigation",
    "rustworkx",
    "samplomatic",
    "scipy",
    "sympy",
)
PIN_FILES = ("requirements.txt", "ci/requirements-ci.txt")
# An import of Perceval creates its data directory and the two below when it finds them absent, so workers that import
# it at once in a fresh container race, and the loser's warning is an error under -W error.
PERCEVAL_DATA = '"${XDG_DATA_HOME:-$HOME/.local/share}/perceval-quandela'
PRODUCER = ("sh", "-c", f'mkdir -p {PERCEVAL_DATA}/logs" {PERCEVAL_DATA}/job_group" && exec "$@"', "sh")
# The thread and loader variables the ledger's records are written under: single-threaded libraries fix the
# reduction order. numpy and OpenBLAS select their kernels from the CPU that runs ``write``, its native numeric path,
# which the record's identity names (docs/design/native-numeric-replay.md); the ledger declares these variables
# rather than reading run_gates.environment_for, so a gate environment change leaves the digest in place.
LEDGER_ARITHMETIC = {
    "BLIS_NUM_THREADS": "1",
    "GLIBC_TUNABLES": "glibc.rtld.optional_static_tls=4096",
    "MKL_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "QISKIT_NUM_PROCS": "1",
    "RAYON_NUM_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
}


def arithmetic_environment() -> dict[str, str]:
    """The arithmetic variables every record of the ledger was written under."""
    return dict(LEDGER_ARITHMETIC)


def normalized(name: str) -> str:
    return name.lower().replace("_", "-").replace(".", "-")


def arithmetic_pins(root: Path = ROOT) -> dict[str, str]:
    """The version of each ARITHMETIC_PINS distribution as the pin files of root name it."""
    pinned: dict[str, str] = {}
    for name in PIN_FILES:
        pinned.update({normalized(key): value for key, value in pins.read_pins(root / name).items()})
    missing = sorted(set(ARITHMETIC_PINS) - set(pinned))
    if missing:
        raise ValueError(f"{', '.join(PIN_FILES)} pin no {', '.join(missing)}")
    return {name: pinned[name] for name in sorted(ARITHMETIC_PINS)}


def image_id(root: Path = ROOT) -> str:
    """sha256 over each image input's path and content, the patches of ci/patches/ in name order, the
    arithmetic pins, then the arithmetic environment.

    Only ARITHMETIC_PINS enter from the pin files, as sorted ``name==version`` lines, so a pin of a lint, type or
    test tool, or a comment edit, leaves the digest unchanged.
    """
    paths = [root / name for name in IMAGE_INPUTS] + sorted((root / "ci" / "patches").iterdir())
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    pinned = "\n".join(f"{name}=={version}" for name, version in arithmetic_pins(root).items())
    digest.update(b"arithmetic-pins\0" + pinned.encode() + b"\0")
    digest.update(json.dumps(arithmetic_environment(), sort_keys=True).encode())
    return digest.hexdigest()


def read(root: Path | None = None) -> dict[str, Any]:
    path = LEDGER if root is None else root / LEDGER.relative_to(ROOT)
    if not path.exists():
        return {"schema": SCHEMA, "image": None, "records": {}}
    return dict(json.loads(path.read_text()))


def problems(ledger: dict[str, Any], root: Path = ROOT) -> list[str]:
    """Each way the ledger fails to bind its records to the current image; a ledger binding no record fails,
    so deleting or emptying ci/runner_image_records.json cannot pass ``check``."""
    if ledger.get("schema") != SCHEMA:
        return [f"the ledger's schema is {ledger.get('schema')!r}, not {SCHEMA}"]
    records = ledger.get("records", {})
    if not isinstance(records, dict):
        return ["the ledger's records is not a map"]
    if not records:
        return ["the ledger binds no record; bind each runner-image record with `add`"]
    found = []
    current = image_id(root)
    if records and ledger.get("image") != current:
        found.append(
            f"the runner image or pins changed ({ledger.get('image')} -> {current}); rewrite every record "
            "below with ci/runner_image.sh and bind them all again with one `add`"
        )
    for name, digest in sorted(records.items()):
        path = root / name
        if not path.is_file():
            found.append(f"{name}: missing")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            found.append(f"{name}: bytes differ from the ledger")
        elif found and found[0].startswith("the runner image"):
            found.append(f"{name}: written under {ledger.get('image')}")
    return found


def compared_records(gate: dict[str, Any]) -> list[str]:
    """The repository-relative records a gate's command compares through ci/replay_check.py, ``| cmp -`` or
    --out beside --check or --replay; a producer that compares a path it names internally declares it by hand.
    A path under a shell variable names a scratch output, not a record."""
    lexer = shlex.shlex(gate["cmd"], posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    segments: list[list[str]] = [[]]
    for token in lexer:
        if token in {"&&", "||", ";"}:
            segments.append([])
        else:
            segments[-1].append(token)
    found = []
    for words in segments:
        named = []
        for index, word in enumerate(words[:-1]):
            if word.endswith("replay_check.py"):
                named.append(words[index + 1])
            # cmp of two stored files proves a copy; cmp of standard input or of a scratch output under a shell
            # variable compares a fresh output with the record.
            if word == "cmp" and index + 2 < len(words) and (words[index + 1] == "-" or "$" in words[index + 1]):
                named.append(words[index + 2])
        if "--out" in words[:-1] and ("--check" in words or "--replay" in words):
            named.append(words[words.index("--out") + 1])
        found += [os.path.normpath(os.path.join(gate.get("cwd", "."), name)) for name in named if "$" not in name]
    return found


def holds_float(value: Any) -> bool:
    if isinstance(value, float):
        return True
    if isinstance(value, dict):
        return any(holds_float(item) for item in value.values())
    if isinstance(value, list):
        return any(holds_float(item) for item in value)
    return False


def float_free(path: Path) -> bool:
    """Whether path is a JSON file holding no float, whose replay therefore needs no runner arithmetic."""
    if not path.is_file() or path.suffix != ".json":
        return False
    return not holds_float(json.loads(path.read_text(encoding="utf-8")))


def replay_problems(gates: list[dict[str, Any]], ledger: dict[str, Any], root: Path = ROOT) -> list[str]:
    """Each compared record a gate leaves undeclared, each declared record neither bound, float-free nor
    exempt, and each bound record no gate declares. A declared directory stands for every file under it,
    and an exempt entry covers the files under it."""
    records, exempt = ledger.get("records", {}), ledger.get("exempt", {})
    found, declared = [], set()
    for gate in gates:
        replays = gate.get("replays", [])
        for name in sorted(set(compared_records(gate)) - set(replays)):
            found.append(f"{gate['name']} compares {name} without declaring it in replays")
        for name in replays:
            declared.add(name)
            if name in exempt:
                continue
            path = root / name
            files = sorted(item for item in path.rglob("*") if item.is_file()) if path.is_dir() else [path]
            for item in files:
                member = item.relative_to(root).as_posix()
                declared.add(member)
                if member in exempt or any(member.startswith(f"{entry}/") for entry in exempt):
                    continue
                if member not in records and not float_free(item):
                    found.append(
                        f"{gate['name']} replays {member}, which is not float-free JSON and is not bound; write it "
                        "with `write` and bind it with `add`"
                    )
    for name in sorted(set(records) - declared):
        found.append(f"{name} is bound but no gate declares it in replays")
    for name, reason in sorted(exempt.items()):
        covered = name in declared or any(name.startswith(f"{entry}/") for entry in declared)
        if not covered or not isinstance(reason, str) or not reason.strip():
            found.append(f"exempt {name} needs a declaring gate and a reason")
    return found


def git(root: Path, *arguments: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, check=True).stdout


def tree_blobs(root: Path, commit: str) -> dict[str, str]:
    """Each path of commit with its blob, in path order; a symbolic link has the empty name in place of a blob."""
    rows = git(root, "ls-tree", "-r", "-z", commit).decode("utf-8", errors="surrogateescape").split("\0")
    named = (row.partition("\t") for row in rows if row)
    return dict(sorted((path, "" if head.startswith("120000") else head.split()[2]) for head, _, path in named))


def blob_contents(root: Path, names: set[str]) -> dict[str, bytes]:
    """The content of each named blob. A clone that left its blobs on the server gets all of them by one fetch, where
    git would otherwise open one connection for each."""
    if not names:
        return {}
    listed = "".join(f"{name}\n" for name in sorted(names)).encode()
    promisor = ["git", "config", "--type=bool", "--get", "remote.origin.promisor"]
    if subprocess.run(promisor, cwd=root, capture_output=True, check=False).stdout == b"true\n":
        fetch = ["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--filter=blob:none", "--stdin", "origin"]
        negotiation = ["-c", "fetch.negotiationAlgorithm=noop"]
        subprocess.run(["git", *negotiation, *fetch], cwd=root, input=listed, capture_output=True, check=True)
    batch = ["git", "cat-file", "--batch"]
    reply = subprocess.run(batch, cwd=root, input=listed, capture_output=True, check=True).stdout
    contents, at = {}, 0
    while at < len(reply):
        end = reply.index(b"\n", at)
        name, kind, size = reply[at:end].decode().split()
        if kind != "blob":
            raise ValueError(f"{name} is a {kind}")
        contents[name] = reply[end + 1 : end + 1 + int(size)]
        at = end + int(size) + 2
    return contents


def open_records(gates: list[dict[str, Any]], ledger: dict[str, Any], blobs: dict[str, str]) -> dict[str, str]:
    """Each file a gate declares that the ledger neither binds nor exempts, with the first such gate."""
    records, exempt, paths = ledger.get("records", {}), ledger.get("exempt", {}), list(blobs)
    found: dict[str, str] = {}
    for gate in gates:
        for name in gate.get("replays", []):
            under = paths[bisect.bisect_left(paths, f"{name}/") : bisect.bisect_left(paths, f"{name}0")]
            for member in under or [name]:
                covered = any(member == entry or member.startswith(f"{entry}/") for entry in exempt)
                if member not in records and not covered:
                    found.setdefault(member, gate["name"])
    return found


def loose_entries(gates: list[dict[str, Any]], ledger: dict[str, Any]) -> set[str]:
    """Each bound record no gate declares, and each exemption without a declaring gate or a reason."""
    replays = {name for gate in gates for name in gate.get("replays", [])}

    def declared(name: str) -> bool:
        return name in replays or any(name.startswith(f"{entry}/") for entry in replays)

    found = {f"{name} is bound but no gate declares it in replays" for name in ledger["records"] if not declared(name)}
    for name, reason in ledger.get("exempt", {}).items():
        if not (declared(name) and isinstance(reason, str) and reason.strip()):
            found.add(f"exempt {name} needs a declaring gate and a reason")
    return found


def changed_problems(base: str, root: Path = ROOT) -> list[str]:
    """What replay_problems reports, and each digest that problems reports, on a record that HEAD changes against
    base. It reads git objects, since the checkout of a pull-request job holds no results/; the image and the
    arithmetic of the ledger stay with problems. Both commits hold a ledger, or git fails the check."""

    def state(commit: str) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, str]]:
        gates = json.loads(git(root, "show", f"{commit}:{manifest.GATES}"))["gates"]
        ledger = json.loads(git(root, "show", f"{commit}:ci/runner_image_records.json"))
        return gates, ledger, tree_blobs(root, commit)

    gates, ledger, blobs = state("HEAD")
    old_gates, old_ledger, old_blobs = state(base)
    before = open_records(old_gates, old_ledger, old_blobs)
    found = []
    for gate in gates:
        for name in sorted(set(compared_records(gate)) - set(gate.get("replays", []))):
            found.append(f"{gate['name']} compares {name} without declaring it in replays")
    found.extend(sorted(loose_entries(gates, ledger) - loose_entries(old_gates, old_ledger)))
    unbound = {
        name: gate_name
        for name, gate_name in sorted(open_records(gates, ledger, blobs).items())
        if name not in before or blobs.get(name) != old_blobs.get(name)
    }
    bound = {
        name: digest
        for name, digest in sorted(ledger["records"].items())
        if name not in blobs or (blobs[name], digest) != (old_blobs.get(name), old_ledger["records"].get(name))
    }
    read_whole = {blobs.get(name, "") for name in (*bound, *(name for name in unbound if name.endswith(".json")))}
    contents = blob_contents(root, read_whole - {""})
    for name, gate_name in unbound.items():
        if name not in blobs:
            found.append(f"{gate_name} replays {name}, which HEAD does not hold")
        elif not blobs[name]:
            found.append(f"{gate_name} replays {name}, which is a symbolic link; declare the file it names")
        elif not name.endswith(".json") or holds_float(json.loads(contents[blobs[name]])):
            found.append(
                f"{gate_name} replays {name}, which is not float-free JSON and is not bound; write it with `write` "
                "and bind it with `add`"
            )
    for name, digest in bound.items():
        if not blobs.get(name):
            found.append(f"{name}: {'a symbolic link' if name in blobs else 'missing'}")
        elif hashlib.sha256(contents[blobs[name]]).hexdigest() != digest:
            found.append(f"{name}: bytes differ from the ledger")
    return found


# Caches that any Python, ruff, mypy or pytest run on the host writes. Each tool checks its entries against the source.
TOOL_CACHES = {"__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache"}


def written_since(start_ns: int, root: Path) -> list[Path]:
    """Every file under root, .git and TOOL_CACHES excepted, whose modification time is at or after start_ns."""
    found = []
    for directory, names, files in os.walk(root):
        names[:] = [name for name in names if name != ".git" and name not in TOOL_CACHES]
        for name in files:
            path = Path(directory) / name
            if path.is_file() and not path.is_symlink() and path.stat().st_mtime_ns >= start_ns:
                found.append(path)
    return sorted(found)


# Mounts $2 under a private writable layer in $1 and runs $3... from the mount. The character device 0/0 is overlayfs's
# mark of a deleted name, so each .git that $1/git lists is absent from the mount; $1/parents lists their directories.
# `unshare -m` ends the mount with the command.
OVERLAY = """set -eu
scratch=$1 tree=$2
shift 2
mkdir "$scratch/upper" "$scratch/work" "$scratch/tree"
while IFS= read -r name; do
	mkdir "$scratch/upper/$name"
	chmod --reference="$tree/$name" "$scratch/upper/$name"
done <"$scratch/parents"
while IFS= read -r name; do mknod "$scratch/upper/$name" c 0 0; done <"$scratch/git"
mount -t overlay overlay -o "lowerdir=$tree,upperdir=$scratch/upper,workdir=$scratch/work" "$scratch/tree"
cd "$scratch/tree"
exec sh ci/runner_image.sh "$@"
"""


def tree_state(root: Path) -> tuple[dict[str, tuple[int, ...]], list[str]]:
    """What identifies the content of every entry under root, .git and TOOL_CACHES excepted, and every .git.

    A file or link gives its inode, mode, size and both times; the change time moves even when a program sets the
    modification time back. A directory gives its mode, since its times move with each cache made in it. One that cannot
    be read stops the record. The walk finds its own items, so it stays in one process: 0.32 s for 63,091 entries on the
    build host.
    """
    found: dict[str, tuple[int, ...]] = {}
    hidden, left = [], [""]
    while left:
        prefix = left.pop()
        with os.scandir(f"{root}/{prefix}") as entries:
            for entry in entries:
                relative = prefix + entry.name
                if entry.name == ".git":
                    hidden.append(relative)
                elif entry.name not in TOOL_CACHES:
                    s = entry.stat(follow_symlinks=False)
                    if stat.S_ISDIR(s.st_mode):
                        found[relative] = (s.st_mode,)
                        left.append(f"{relative}/")
                    else:
                        found[relative] = (s.st_mode, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    return found, sorted(hidden)


def list_hidden(scratch: Path, hidden: list[str]) -> None:
    """Write the two lists OVERLAY reads: every .git, and the directories that hold them, each after its own parent."""
    parents = {parent.as_posix() for name in hidden for parent in Path(name).parents} - {"."}
    for name, lines in (("git", hidden), ("parents", sorted(parents))):
        (scratch / name).write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


def write(command: list[str]) -> int:
    """Run command in the runner image over an overlay of the tree, then copy back and receipt what it wrote.

    The container reads the tree through overlayfs and writes into a private layer, so nothing is copied beforehand
    and every file written during the run lies in that layer. The tree must stay still under the mount: a file that
    a host process adds, removes or rewrites during the run may have reached the command, so the run is refused
    without a receipt. .git stays out of the mount; the image carries no git.
    """
    for path in (ROOT, RECEIPTS.parent):
        if any(character in str(path) for character in ",:\\"):
            raise SystemExit(f"{path}: overlayfs reads ',', ':' and '\\' in a mount path as separators")
    image = image_id()
    RECEIPTS.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["sh", str(ROOT / "ci" / "runner_image_setup.sh")], cwd=ROOT, check=False)
    scratch = Path(tempfile.mkdtemp(prefix="write-", dir=RECEIPTS.parent))
    try:
        before, hidden = tree_state(ROOT)
        list_hidden(scratch, hidden)
        # A mode change copies a file up with its old time, and those bytes came from the host. The kernel stamps a
        # write with its coarse clock, which trails time.time_ns() by at most one tick (10 ms at HZ=100); the pause
        # puts every file of the tree below the margin.
        time.sleep(0.05)
        start = time.time_ns() - 10_000_000
        # env applies the ledger's arithmetic after ci/gate_env.py assigns the gate environment, so it wins.
        pinned = ["env", *(f"{name}={value}" for name, value in sorted(LEDGER_ARITHMETIC.items()))]
        mounted = ["podman", "unshare", "unshare", "-m", "sh", "-c", OVERLAY, "sh", str(scratch), str(ROOT)]
        status = subprocess.run([*mounted, *pinned, *PRODUCER, *command], cwd=ROOT, check=False)
        if status.returncode != 0:
            return status.returncode
        after, shown = tree_state(ROOT)
        moved = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
        moved += sorted(set(hidden) ^ set(shown))
        if moved:
            raise SystemExit(f"the tree changed during the run, so nothing is receipted; run it again: {moved[:10]}")
        rows = []
        layer = scratch / "upper"
        for path in written_since(start, layer):
            name = path.relative_to(layer).as_posix()
            (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, ROOT / name)
            rows.append({"path": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "image": image})
    finally:
        # overlayfs leaves its index directory work/work without permissions.
        for directory in (scratch / "work").glob("*"):
            directory.chmod(0o700)
        shutil.rmtree(scratch)
    with RECEIPTS.open("a", encoding="utf-8") as stream:
        stream.writelines(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    return 0


def receipted(name: str, digest: str, image: str) -> bool:
    """Whether a receipt shows ci/runner_image.sh writing these bytes at this path under this image."""
    if not RECEIPTS.is_file():
        return False
    wanted = {"path": name, "sha256": digest, "image": image}
    return any(json.loads(line) == wanted for line in RECEIPTS.read_text(encoding="utf-8").splitlines() if line)


def main(argv: list[str]) -> int:
    command, paths = (argv[0], argv[1:]) if argv else ("", [])
    if command == "id":
        print(image_id())
        return 0
    if command == "write" and paths:
        return write(paths)
    if command == "changed" and len(paths) == 1:
        found = changed_problems(paths[0])
        for line in found:
            print(line)
        return 1 if found else 0
    ledger = read()
    if command == "check":
        if not LEDGER.is_file():
            print(f"{LEDGER.relative_to(ROOT)} is missing")
            return 1
        found = problems(ledger) + replay_problems(manifest.gates(ROOT), ledger)
        for line in found:
            print(line)
        return 1 if found else 0
    if command == "add" and paths:
        records = dict(ledger.get("records", {}))
        current = image_id()
        named = {(Path.cwd() / name).resolve().relative_to(ROOT).as_posix() for name in paths}
        if records and ledger.get("image") != current:
            # A new image rebinds the ledger only when every record bound under the old one is supplied again.
            left = sorted(set(records) - named)
            if left:
                raise SystemExit("\n".join([*problems(ledger), f"add every bound record at once; missing: {left}"]))
            records = {}
        digests = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in sorted(named)}
        unreceipted = [name for name, digest in digests.items() if not receipted(name, digest, current)]
        if unreceipted:
            raise SystemExit(
                f"no runner-image receipt for these bytes: {unreceipted}; write each record with "
                '`"$PYTHON" ci/runner_image_records.py write sh -c \'"$PYTHON" PRODUCER ...\'`'
            )
        records.update(digests)
        bound = {**ledger, "schema": SCHEMA, "image": current, "records": dict(sorted(records.items()))}
        text = json.dumps(bound, indent=1)
        LEDGER.write_text(text + "\n")
        return 0
    raise SystemExit("usage: runner_image_records.py id | check | changed BASE | add PATH... | write COMMAND...")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
