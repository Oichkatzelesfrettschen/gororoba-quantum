"""The `sources-122` gate type-checks docs/evidence in several mypy processes.

mypy names a source by crawling up from its directory to an explicit package base (an entry of MYPYPATH or the
working directory): when every directory name on the way is a Python identifier the name is the dotted path, and
when one is not, as under a hyphenated evidence directory, the name is the bare file stem (measured with mypy
2.4.1: the single sweep reports the duplicates `make_kernels`, `runner`, `common` and `analyze`). Two files of one
process that receive the same name stop that process before it checks anything (`Duplicate module named ...`).
The gate therefore excludes one directory of each colliding pair from its sweep and gives it a process of its
own. These tests hold the partition: no process holds two sources of one module name, the processes together
cover every tracked Python file the single sweep covered, and every process runs with any failure reaching the
gate's exit status.

The pull-request check `sh ci/pr_checks.sh types` reads the code directories and a named list of docs scripts, so
its sources and the gate's differ, and some evidence scripts are a source of neither. The gate's `scope` field in
ci/gates.json states the difference: `scope_text` below writes that statement from constants, and the last tests
hold each constant to the two commands in both directions.
"""

from __future__ import annotations

import ast
import json
import re
import shlex
import subprocess
import tomllib
from collections import defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

import manifest

ROOT = Path(__file__).resolve().parents[2]
GATE = "sources-122"
JOIN = " || rc=1; "
# The first process of the gate before the partition: one sweep with the exclusions it already had. The two
# a5-exceptional-fibers exclusions hold retained copies of run directories (working/ and scratch-runs/), whose
# scripts repeat module names of the tracked evidence scripts and are records, not checked code.
SINGLE_SWEEP = (
    'MYPYPATH=docs "$PYTHON" ci/pinned_tool.py mypy --explicit-package-bases'
    " --exclude 'ibm-fez-actor-pilot/analyze[.]py$' --exclude 'a5-exceptional-fibers/working/'"
    " --exclude 'a5-exceptional-fibers/scratch-runs/'"
    " docs/verify_sources.py docs/check_verify_sources.py docs/evidence"
)
SINGLE_SWEEP_COLLISIONS = {"analyze", "common", "make_kernels", "runner"}
# The roots under which the types lane of ci/pr_checks.sh names a docs script that the gate leaves out.
ANALYSIS = "docs/evidence/a5-exceptional-fibers/scratch-runs/analysis/"
OUTSIDE_THE_GATE = (
    "docs/evidence/a5-exceptional-fibers/working/",
    "docs/evidence/a5-exceptional-fibers/scratch-runs/",
)
VERIFIERS = ("docs/verify_sources.py", "docs/check_verify_sources.py")
LISTED_OUTSIDE_THE_GATE = (
    "docs/evidence/a5-exceptional-fibers/working/",
    "docs/archive/",
    "docs/notes/",
    "docs/sources/",
)


def _same(found: object, expected: object) -> None:
    if found != expected:
        raise AssertionError((found, expected))


def _gates(node: Any) -> list[dict[str, Any]]:
    if isinstance(node, dict):
        own = [node] if "name" in node and "cmd" in node else []
        return own + [gate for value in node.values() for gate in _gates(value)]
    if isinstance(node, list):
        return [gate for value in node for gate in _gates(value)]
    return []


def gate_command() -> str:
    manifest = json.loads((ROOT / "ci" / "gates.json").read_text(encoding="utf-8"))
    commands = [gate["cmd"] for gate in _gates(manifest) if gate["name"] == GATE]
    _same(len(commands), 1)
    return str(commands[0])


def processes(command: str) -> list[str]:
    """The mypy processes of a command of the form `rc=0; P1 || rc=1; P2 || rc=1; ... exit $rc`."""
    prefix, suffix = "rc=0; ", " || rc=1; exit $rc"
    if not command.startswith(prefix) or not command.endswith(suffix):
        raise AssertionError(f"the gate command does not aggregate its exit status: {command[:60]} ... {command[-30:]}")
    return command[len(prefix) : -len(suffix)].split(JOIN)


def tracked_python_files() -> list[str]:
    listed = subprocess.run(
        ["git", "ls-files", "docs/*.py"], cwd=ROOT, capture_output=True, text=True, check=True, timeout=60
    )
    return sorted(listed.stdout.split())


def sources(process: str, files: list[str]) -> tuple[list[str], list[str]]:
    """The tracked files one mypy process checks, and its package bases (MYPYPATH and the working directory)."""
    words = shlex.split(process)
    bases = ["."] + [word.split("=", 1)[1] for word in words if word.startswith("MYPYPATH=")]
    arguments = words[words.index("mypy") + 1 :]
    excludes: list[re.Pattern[str]] = []
    targets: list[str] = []
    position = 0
    while position < len(arguments):
        if arguments[position] == "--exclude":
            excludes.append(re.compile(arguments[position + 1]))
            position += 2
        elif arguments[position].startswith("--"):
            position += 1
        else:
            targets.append(arguments[position])
            position += 1
    chosen = [
        path
        for path in files
        if any(path == target or path.startswith(target.rstrip("/") + "/") for target in targets)
        and not any(pattern.search(path) for pattern in excludes)
    ]
    return chosen, bases


def module_name(path: str, bases: list[str]) -> str:
    """mypy's module name of a source under `--explicit-package-bases` with namespace packages."""
    file = PurePosixPath(path)
    parts = [file.stem]
    directory = file.parent
    while str(directory) not in bases:
        if not directory.name.isidentifier():
            return file.stem
        parts.append(directory.name)
        directory = directory.parent
    return ".".join(reversed(parts))


def collisions(process: str, files: list[str]) -> dict[str, list[str]]:
    chosen, bases = sources(process, files)
    by_name: dict[str, list[str]] = defaultdict(list)
    for path in chosen:
        by_name[module_name(path, bases)].append(path)
    return {name: paths for name, paths in by_name.items() if len(paths) > 1}


def test_the_single_sweep_holds_the_four_known_collisions() -> None:
    # A subset: a later same-named pair that the partition already separates adds a name here and breaks nothing.
    found = set(collisions(SINGLE_SWEEP, tracked_python_files()))
    _same(sorted(SINGLE_SWEEP_COLLISIONS - found), [])


def test_no_process_of_the_gate_holds_two_sources_of_one_module_name() -> None:
    files = tracked_python_files()
    found = {process: collisions(process, files) for process in processes(gate_command())}
    _same({process: names for process, names in found.items() if names}, {})


def test_the_processes_cover_the_single_sweep_and_each_source_once() -> None:
    files = tracked_python_files()
    swept = set(sources(SINGLE_SWEEP, files)[0])
    counted: dict[str, int] = defaultdict(int)
    for process in processes(gate_command()):
        for path in sources(process, files)[0]:
            counted[path] += 1
    _same(sorted(swept - set(counted)), [])
    _same(sorted(path for path, count in counted.items() if count > 1), [])
    # The sweep's own exclusions stay: the files with their own processes (the actor-pilot analysis and the
    # generators of the a5 scratch-run analysis tables), and the ignored retained copies.
    extra = sorted(set(counted) - swept)
    analysis = "docs/evidence/a5-exceptional-fibers/scratch-runs/analysis/"
    _same(
        extra,
        [
            analysis + "exports_audit.py",
            analysis + "hilbert_samuel.py",
            analysis + "scratch_ranks.py",
            analysis + "scratch_tables.py",
            "docs/evidence/ibm-fez-actor-pilot/analyze.py",
        ],
    )


def test_a_bare_import_in_a_separated_directory_names_its_sibling() -> None:
    files = tracked_python_files()
    directory = "docs/evidence/vacuum_endpoint_information"
    own = [process for process in processes(gate_command()) if process.endswith(" " + directory)]
    _same(len(own), 1)
    chosen, bases = sources(own[0], files)
    _same(module_name(f"{directory}/probe.py", bases), "probe")
    _same(f"{directory}/check_probe.py" in chosen, True)
    sweep_files, sweep_bases = sources(processes(gate_command())[0], files)
    _same([path for path in sweep_files if path.startswith(directory + "/")], [])
    # In the sweep the bare name `probe` belongs to a file under a hyphenated directory.
    named_probe = [path for path in sweep_files if module_name(path, sweep_bases) == "probe"]
    _same(named_probe, ["docs/evidence/hhl-qsvt-falsify/probe.py"])


def _run_skeleton(count: int, failing: int | None) -> tuple[int, list[str]]:
    steps = [f"{{ echo {index}; {'false' if index == failing else 'true'}; }}" for index in range(count)]
    command = "rc=0; " + JOIN.join(steps) + " || rc=1; exit $rc"
    _same(len(processes(command)), count)
    done = subprocess.run(["sh", "-c", "set -eu\n" + command], capture_output=True, text=True, check=False, timeout=30)
    return done.returncode, done.stdout.split()


def test_every_process_runs_and_any_failure_fails_the_gate() -> None:
    count = len(processes(gate_command()))
    everything = [str(index) for index in range(count)]
    _same(_run_skeleton(count, None), (0, everything))
    for failing in range(count):
        _same(_run_skeleton(count, failing), (1, everything))


def test_a_chain_that_stops_at_the_first_failure_is_rejected() -> None:
    chained = " && ".join(processes(gate_command()))
    try:
        processes(chained)
    except AssertionError:
        return
    raise AssertionError("a command joined by && passed as an aggregating command")


def gate_sources() -> set[str]:
    files = tracked_python_files()
    return {path for process in processes(gate_command()) for path in sources(process, files)[0]}


def lane_scripts(text: str) -> set[str]:
    """The docs scripts that the types lane of a ci/pr_checks.sh text hands mypy, repository-relative.

    The lane builds one list in the variable typed_files, a first double-quoted assignment and appends of the form
    typed_files="$typed_files ...", and hands it to one mypy command. Any other form (a nested case, an assignment
    that drops the earlier value or sits inside another statement, a single-quoted value, a docs path on the mypy
    line itself, a second mypy command) is refused, since this reader would then differ from the shell.
    """
    lane = text[text.index("\ntypes)") :]
    lane = lane[: lane.index(";;")]
    lines = [line.strip() for line in lane.splitlines() if not line.strip().startswith("#")]
    if any(line.startswith("case ") for line in lines):
        raise AssertionError("the types lane holds a nested case; lane_scripts reads one list only")
    assigned = [line for line in lines if line.startswith("typed_files=")]
    if sum(line.count("typed_files=") for line in lines) != len(assigned):
        raise AssertionError("an assignment of typed_files inside another statement")
    words: list[str] = []
    for index, line in enumerate(assigned):
        found = re.fullmatch(r'typed_files="([^"]*)"', line)
        if found is None:
            raise AssertionError(f"an assignment of typed_files in another form: {line[:80]}")
        value = found.group(1).split()
        if index and value[:1] != ["$typed_files"]:
            raise AssertionError(f"an assignment that drops the earlier list: {line[:80]}")
        words += [word for word in value if word != "$typed_files"]
    commands = [line for line in lines if " mypy " in f" {line} " and not line.startswith("typed_files=")]
    if len(commands) != 1 or "$typed_files" not in commands[0].split():
        raise AssertionError(f"the types lane does not hand typed_files to one mypy command: {commands}")
    if any(word.startswith("../docs/") for word in commands[0].split()):
        raise AssertionError("the mypy command of the types lane names a docs path outside typed_files")
    return {word.removeprefix("../") for word in words if word.startswith("../docs/")}


def types_lane_docs_scripts() -> set[str]:
    return lane_scripts((ROOT / "ci" / "pr_checks.sh").read_text(encoding="utf-8"))


def evidence_scripts() -> set[str]:
    return {path for path in tracked_python_files() if path.startswith("docs/evidence/")}


def scope_text() -> str:
    """The scope statement of the gate, written from the constants that the tests below hold to the two commands."""
    first, second = OUTSIDE_THE_GATE
    listed = ", ".join(LISTED_OUTSIDE_THE_GATE[:-1]) + " and " + LISTED_OUTSIDE_THE_GATE[-1]
    return (
        "On a pull request the check sh ci/pr_checks.sh types names as mypy sources the code directories and a list"
        " of scripts, and no other script under docs/evidence; this gate runs by hand through ci/run_gates.py or"
        " sh ci/pr_checks.sh gates and in no workflow."
        f" The gate names as sources every tracked Python file under docs/evidence outside {first} and {second},"
        f" the files of {ANALYSIS}, and {VERIFIERS[0]} and {VERIFIERS[1]}."
        f" A script under those two directories and outside {ANALYSIS} that the list omits is a source of neither"
        " command. mypy also checks a module that a named source imports, so either command can read a sibling"
        " script that it does not name."
        f" The list also names scripts this gate leaves out, under {listed}."
    )


def test_the_scope_is_the_statement_these_tests_hold() -> None:
    scopes = [gate.get("scope") for gate in manifest.gates(ROOT) if gate["name"] == GATE]
    _same(scopes, [scope_text()])


def workflow_lines_that_run_gates(directory: Path) -> list[str]:
    forms = ("run_gates", "premerge_gates", "pr_checks.sh gates", "gates.json")
    return [
        f"{workflow.name}: {line.strip()}"
        for workflow in sorted([*directory.glob("*.yml"), *directory.glob("*.yaml")])
        for line in workflow.read_text(encoding="utf-8").splitlines()
        if not line.strip().startswith("#") and any(form in line for form in forms)
    ]


def test_no_workflow_runs_the_gates(tmp_path: Path) -> None:
    workflows = ROOT / ".github" / "workflows"
    if not list(workflows.glob("*.yml")):
        raise AssertionError("no workflow file found")
    _same(workflow_lines_that_run_gates(workflows), [])
    (tmp_path / "nightly.yaml").write_text("jobs:\n  a:\n    steps:\n      - run: sh ci/pr_checks.sh gates\n")
    (tmp_path / "other.yml").write_text("# python ci/run_gates.py\n      - run: python ci/run_gates.py --list\n")
    _same(len(workflow_lines_that_run_gates(tmp_path)), 2)


def test_the_types_lane_names_tracked_docs_scripts() -> None:
    listed = types_lane_docs_scripts()
    if not listed:
        raise AssertionError("the types lane parser found no docs script")
    _same(sorted(listed - set(tracked_python_files())), [])


def test_the_gate_names_the_evidence_scripts_outside_the_two_directories_and_no_others() -> None:
    evidence, gate = evidence_scripts(), gate_sources()
    excluded = {path for path in evidence if path.startswith(OUTSIDE_THE_GATE) and not path.startswith(ANALYSIS)}
    # Both directions: a directory the excludes newly drop, and one they newly read, each change the scope.
    _same(sorted((evidence - gate) ^ excluded), [])
    _same(sorted(set(VERIFIERS) - gate), [])
    _same(sorted(gate - evidence - set(VERIFIERS)), [])
    for root in (*OUTSIDE_THE_GATE, ANALYSIS):
        if not any(path.startswith(root) for path in evidence):
            raise AssertionError(f"no tracked evidence script under {root}; the scope statement is stale")


def test_some_evidence_script_is_a_source_of_neither_command() -> None:
    neither = evidence_scripts() - gate_sources() - types_lane_docs_scripts()
    if not neither:
        raise AssertionError("every evidence script is a source of a command; the scope statement is stale")
    _same(sorted(path for path in neither if not path.startswith(OUTSIDE_THE_GATE) or path.startswith(ANALYSIS)), [])


def test_the_gate_alone_names_most_evidence_scripts() -> None:
    evidence = evidence_scripts()
    alone = (gate_sources() & evidence) - types_lane_docs_scripts()
    if 2 * len(alone) <= len(evidence):
        raise AssertionError(f"the gate alone names {len(alone)} of {len(evidence)} evidence scripts")


def test_each_stated_root_holds_a_listed_script_outside_the_gate() -> None:
    outside = types_lane_docs_scripts() - gate_sources()
    _same(sorted(path for path in outside if not path.startswith(LISTED_OUTSIDE_THE_GATE)), [])
    _same([root for root in LISTED_OUTSIDE_THE_GATE if not any(path.startswith(root) for path in outside)], [])


def test_a_named_source_imports_a_sibling_that_neither_command_names() -> None:
    # The instance behind the scope's sentence on imports: mypy follows the import and checks the sibling.
    probe = "docs/evidence/a5-exceptional-fibers/working/runs/e8-vb-boost-family-p32029/boost_chart_probe.py"
    sibling = str(PurePosixPath(probe).with_name("boost_family.py"))
    _same(probe in types_lane_docs_scripts(), True)
    _same(sibling in evidence_scripts() - gate_sources() - types_lane_docs_scripts(), True)
    if not re.search(r"^import boost_family\b", (ROOT / probe).read_text(encoding="utf-8"), re.MULTILINE):
        raise AssertionError(f"{probe} no longer imports boost_family; name another instance or drop the sentence")


def imported_modules(text: str, package: str = "gororoba_quantum") -> tuple[set[str], set[str]]:
    """(bare, qualified): the top-level names a source imports, and the names it imports through the package, as
    `package.NAME` or as `from package import NAME`."""
    bare: set[str] = set()
    qualified: set[str] = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            modules = [alias.name.split(".") for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            modules = [node.module.split(".")]
            if modules[0] == [package]:
                qualified.update(alias.name for alias in node.names)
        else:
            continue
        for parts in modules:
            if parts[0] != package:
                bare.add(parts[0])
            elif len(parts) > 1:
                qualified.add(parts[1])
    return bare, qualified


def modules_imported_under_two_names(texts: dict[str, str], package: set[str]) -> dict[str, tuple[str, str]]:
    """Package modules that one source imports bare and another through the package, each with one such source."""
    bare: dict[str, str] = {}
    qualified: dict[str, str] = {}
    for source in sorted(texts):
        plain, through = imported_modules(texts[source])
        for name in plain & package:
            bare.setdefault(name, source)
        for name in through & package:
            qualified.setdefault(name, source)
    return {name: (bare[name], qualified[name]) for name in sorted(bare.keys() & qualified.keys())}


def test_no_gate_source_imports_a_package_module_under_a_second_name() -> None:
    """mypy stops a pass that reads one file as two modules: gororoba_quantum/parallel.py is `parallel` to a source
    that puts the package directory on its path and `gororoba_quantum.parallel` to one that imports it through the
    package, and the gate's sources take the first form."""
    package = {path.stem for path in (ROOT / "gororoba_quantum").glob("*.py")} - {"__init__"}
    package |= {path.parent.name for path in (ROOT / "gororoba_quantum").glob("*/*.py")}
    texts = {source: (ROOT / source).read_text(encoding="utf-8") for source in gate_sources()}
    _same(modules_imported_under_two_names(texts, package), {})
    bare = {"a.py": "import parallel\n"}
    for second in (
        "def f():\n    from gororoba_quantum.parallel import ordered_map\n",
        "from gororoba_quantum import parallel as p\n",
        "import gororoba_quantum.parallel\n",
        "from gororoba_quantum.parallel.inner import x\n",
    ):
        _same(modules_imported_under_two_names(bare | {"b.py": second}, {"parallel"}), {"parallel": ("a.py", "b.py")})
    for second in (
        '"""\nfrom gororoba_quantum.parallel import ordered_map\n"""\n',
        "from gororoba_quantum import other\n",
        "from . import parallel\n",
    ):
        _same(modules_imported_under_two_names(bare | {"b.py": second}, {"parallel"}), {})


def test_the_excludes_are_the_ones_this_reader_parses() -> None:
    # sources() reads `--exclude PATTERN` alone; another spelling or a configured exclude would hide files from it.
    command = gate_command()
    for form in ("--exclude=", " -p ", " -m "):
        if form in command:
            raise AssertionError(f"the gate command uses {form.strip()}, which sources() does not read")
    configured = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8")).get("tool", {}).get("mypy", {})
    _same(configured.get("exclude"), None)


def test_the_lane_reader_refuses_forms_it_cannot_read() -> None:
    head = "\ntypes)\n"
    tail = "\n\tmypy . $typed_files\n\t;;\n"
    good = head + '\ttyped_files="../docs/a.py ../results/b.py"\n\t# typed_files="../docs/no.py"\n'
    good += '\ttyped_files="$typed_files ../docs/c.py"' + tail
    _same(lane_scripts(good), {"docs/a.py", "docs/c.py"})
    refused = (
        head + '\ttyped_files="../docs/a.py"\n\ttyped_files="../docs/b.py"' + tail,
        head + "\ttyped_files='../docs/a.py'" + tail,
        head + '\tcase "$x" in\n\ta) typed_files="../docs/a.py" ;;\n\tesac' + tail,
        head + '\ttyped_files="../docs/a.py"\n\tmypy ../docs/a.py\n\t;;\n',
        head + '\ttyped_files="../docs/a.py"\n\tmypy . $typed_files ../docs/b.py\n\t;;\n',
        head + '\ttyped_files="../docs/a.py"\n\tmypy . $typed_files\n\tmypy ../docs/b.py\n\t;;\n',
        head + '\ttyped_files="../docs/a.py"\n\tif false; then typed_files="../docs/b.py"; fi' + tail,
    )
    for text in refused:
        try:
            lane_scripts(text)
        except AssertionError:
            continue
        raise AssertionError(f"lane_scripts read a lane it cannot follow: {text!r}")
