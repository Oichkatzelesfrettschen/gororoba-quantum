"""The library register covers pinned dependencies and scientific alternatives."""

import copy
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import hypercomplex_libraries as registry
import pytest
from hypercomplex_libraries import (
    ROOT,
    _file_imports,
    check_execution_coverage,
    check_import_coverage,
    check_import_projection,
    check_inventory_denominator,
    current_imports,
    execution_declarations,
    external_roots,
    inventory,
    main,
    markdown,
    project_imports,
    row_role,
    tracked_sources,
)

from parallel import ordered_map


@pytest.mark.audit
def test_inventory_covers_locks_and_independent_roles() -> None:
    records = {row["distribution"]: row for row in inventory()["libraries"]}
    for name in ("libqasm", "qxelarator", "hyprat", "octonion", "python-flint", "cryptography", "qutip"):
        if name not in records or not records[name]["role"]:
            raise RuntimeError(f"missing explained library: {name}")
    if records["hypercomplex-algebra"]["independent_algebra_witness"]:
        raise RuntimeError("a wrapper must not count as an independent witness")
    if records["pyadic"]["hardware_execution"]:
        raise RuntimeError("coefficient arithmetic does not submit quantum jobs")


@pytest.mark.audit
def test_documented_candidates_and_provider_adapters_have_roles() -> None:
    rows = {row["distribution"]: row for row in inventory()["libraries"]}
    for name in (
        "qiskit-addon-aqc-tensor",
        "qiskit-addon-cutting",
        "qiskit-noise-learning",
        "openquantum-sdk-pennylane",
        "numga",
        "padic",
    ):
        if name not in rows or not rows[name]["documentation_mentions"]:
            raise RuntimeError(f"documented candidate lacks a source-bound role: {name}")
    for prose in ("github", "pypi", "probe", "not", "aur"):
        if prose in rows:
            raise RuntimeError(f"a documentation word became a distribution: {prose}")
    for name in (
        "openquantum-sdk-pennylane",
        "openquantum-sdk-cirq",
        "openquantum-sdk-qrisp",
        "openquantum-mcp",
        "qiskit-experiments",
    ):
        if not rows[name]["hardware_execution"]:
            raise RuntimeError(f"a provider acquisition surface needs an execution boundary: {name}")


def test_runtime_manifest_and_dispatch_pin_discovery(tmp_path: Path) -> None:
    dispatcher = tmp_path / "scripts/kaggle_run.py"
    dispatcher.parent.mkdir()
    manifest = tmp_path / "docs/runtime-pins.txt"
    manifest.parent.mkdir()
    manifest.write_text("manifest-only==1.2.3\n")
    dispatcher.write_text(
        'RUNTIME_PINS_FILE = "docs/runtime-pins.txt"\n'
        'GPU_AER_PINS = {"cu13": ("dispatch-only==4.5.6",)}\n'
        'def submit():\n    raise RuntimeError("dispatcher must remain unexecuted")\n'
    )
    declarations, sources = execution_declarations(tmp_path)
    if declarations["manifest-only"] != {"docs/runtime-pins.txt:1": "1.2.3"}:
        raise RuntimeError("the referenced runtime manifest was omitted")
    if declarations["dispatch-only"] != {"scripts/kaggle_run.py:2:GPU_AER_PINS": "4.5.6"}:
        raise RuntimeError("the dispatch literal was omitted")
    record: dict[str, Any] = {
        "libraries": [{"distribution": name, "declared_versions": pins} for name, pins in declarations.items()],
        "sources_sha256": sources,
    }
    check_execution_coverage(record, tmp_path)
    for name in declarations:
        changed = copy.deepcopy(record)
        changed["libraries"] = [row for row in changed["libraries"] if row["distribution"] != name]
        with pytest.raises(ValueError, match="execution pin coverage differs"):
            check_execution_coverage(changed, tmp_path)
    manifest.write_text("manifest-only==1.2.4\nnew-manifest-pin==3.0\n")
    with pytest.raises(ValueError, match="execution pin coverage differs"):
        check_execution_coverage(record, tmp_path)


def test_retained_execution_inventory_covers_authoritative_sources() -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    check_execution_coverage(record, ROOT)
    rows = {row["distribution"]: row for row in record["libraries"]}
    for name in ("qiskit-aer-gpu-cu13", "custatevec-cu13", "cutensornet-cu13", "cutensor-cu13"):
        if rows[name]["independent_algebra_witness"] or not rows[name]["declared_versions"]:
            raise RuntimeError(f"GPU runtime requires provenance and shared-engine boundaries: {name}")
    for name in ("cvxpy", "scs", "clarabel", "osqp"):
        if rows[name]["independent_algebra_witness"] or "infrastructure:" in rows[name]["role"]:
            raise RuntimeError(f"solver needs a qualified scientific role: {name}")


def test_check_rejects_omitted_requirement_library(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    record["libraries"] = [row for row in record["libraries"] if row["distribution"] != "cryptography"]
    record["coverage_counts"]["distributions"] = len(record["libraries"])
    (tmp_path / "libraries.json").write_text(json.dumps(record))
    monkeypatch.setattr(sys, "argv", ["hypercomplex_libraries.py", "--out", str(tmp_path), "--check"])
    with pytest.raises(ValueError, match="inventory declared library coverage differs: cryptography"):
        main()


def test_multiproduct_workflow_admission_differs_from_cvxpy_installation() -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    rows = {row["distribution"]: row for row in record["libraries"]}
    addon = rows["qiskit-addon-mpf"]
    for text in ("multiproduct-formula", "CVXPY", "2026-10-16", "admission", "solver residuals"):
        if text not in addon["role"]:
            raise RuntimeError(f"multiproduct workflow needs explicit scope: {text}")
    if "not installed" in addon["role"]:
        raise RuntimeError("a historical dependency observation became a current installation claim")
    if "docs/notes/qiskit-ecosystem.md:201" not in addon["role_sources"]:
        raise RuntimeError("the dated optional-workflow decision lost its source")
    if rows["cvxpy"]["observed_host_version"] != "1.9.3":
        raise RuntimeError("the retained host CVXPY observation changed")


@pytest.mark.parametrize("alias", [False, True])
def test_inventory_rejects_duplicate_normalized_distribution_names(alias: bool) -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    duplicate = copy.deepcopy(next(row for row in record["libraries"] if row["distribution"] == "numpy-quaternion"))
    if alias:
        duplicate["distribution"] = "NumPy_Quaternion"
    record["libraries"].append(duplicate)
    with pytest.raises(ValueError, match="distribution names repeat after normalization"):
        check_inventory_denominator(record, ROOT)


@pytest.mark.parametrize(
    "field", ["distributions", "execution_pin_distributions", "execution_pin_declarations", "execution_source_files"]
)
@pytest.mark.parametrize("value", [None, True, 347.0, "347", -1, 999, float("inf"), float("nan")])
def test_inventory_rejects_edited_or_noninteger_counts(field: str, value: Any) -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    record["coverage_counts"][field] = value
    with pytest.raises(ValueError, match=f"inventory coverage count differs: {field}"):
        check_inventory_denominator(record, ROOT)


@pytest.mark.parametrize("change", ["missing", "extra"])
def test_inventory_rejects_count_field_membership_changes(change: str) -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    if change == "missing":
        record["coverage_counts"].pop("distributions")
    else:
        record["coverage_counts"]["extra"] = 0
    with pytest.raises(ValueError, match="inventory coverage count fields differ"):
        check_inventory_denominator(record, ROOT)


@pytest.mark.parametrize(
    "source",
    [
        "scripts/hypercomplex_libraries.py",
        "docs/state/hypercomplex-libraries/solver-role-grounding.json",
        "docs/notes/iqm/python-stack-versions.json",
    ],
)
def test_check_rejects_missing_declared_source_hash(
    source: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    record["sources_sha256"].pop(source)
    (tmp_path / "libraries.json").write_text(json.dumps(record))
    (tmp_path / "libraries.md").write_text(markdown(record))
    monkeypatch.setattr(sys, "argv", ["hypercomplex_libraries.py", "--out", str(tmp_path), "--check"])
    with pytest.raises(ValueError, match="inventory declared source coverage differs"):
        main()


def test_check_rejects_extra_source_hash(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import hashlib

    record = json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())
    record["sources_sha256"]["AGENTS.md"] = hashlib.sha256((ROOT / "AGENTS.md").read_bytes()).hexdigest()
    (tmp_path / "libraries.json").write_text(json.dumps(record))
    (tmp_path / "libraries.md").write_text(markdown(record))
    monkeypatch.setattr(sys, "argv", ["hypercomplex_libraries.py", "--out", str(tmp_path), "--check"])
    with pytest.raises(ValueError, match="inventory declared source coverage differs"):
        main()


@pytest.fixture
def import_snapshot(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    source = tmp_path / "scripts/consumer.py"
    source.parent.mkdir()
    source.write_text("import numpy\nimport unresolved_probe\n")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "add", "scripts/consumer.py"], cwd=tmp_path, check=True)
    record: dict[str, Any] = {
        "libraries": [{"distribution": "numpy"}, {"distribution": "scipy"}],
        "import_root_distributions": {"numpy": ["numpy"], "scipy": ["scipy"], "unresolved_probe": []},
    }
    check_import_coverage(record, tmp_path)
    return tmp_path, record


def test_imports_are_computed_from_the_tree_at_call_time(import_snapshot: tuple[Path, dict[str, Any]]) -> None:
    root, record = import_snapshot
    if current_imports(record, root) != ({"numpy": ["scripts/consumer.py"]}, ["unresolved_probe"]):
        raise RuntimeError("the computed importers differ from the tree")
    source = root / "scripts/consumer.py"
    source.write_text(source.read_text() + "import scipy\n")
    (root / "scripts/new_tool.py").write_text("import scipy\n")
    subprocess.run(["git", "add", "scripts/new_tool.py"], cwd=root, check=True)
    imports, unresolved = current_imports(record, root)
    expected = {"numpy": ["scripts/consumer.py"], "scipy": ["scripts/consumer.py", "scripts/new_tool.py"]}
    if imports != expected or unresolved != ["unresolved_probe"]:
        raise RuntimeError("the computed importers ignore a tracked change")


@pytest.mark.parametrize("change", ["add_mapped", "remove", "new_file"])
def test_mapped_import_changes_need_no_regeneration(import_snapshot: tuple[Path, dict[str, Any]], change: str) -> None:
    root, record = import_snapshot
    source = root / "scripts/consumer.py"
    if change == "add_mapped":
        source.write_text(source.read_text() + "import scipy\n")
    elif change == "remove":
        source.write_text(source.read_text().replace("import numpy\n", ""))
    else:
        (root / "scripts/new_tool.py").write_text("import json\nimport scipy\n")
        subprocess.run(["git", "add", "scripts/new_tool.py"], cwd=root, check=True)
    check_import_coverage(record, root)


def test_an_undeclared_import_root_fails_the_coverage_check(import_snapshot: tuple[Path, dict[str, Any]]) -> None:
    root, record = import_snapshot
    (root / "scripts/new_tool.py").write_text("import brand_new_distribution\n")
    subprocess.run(["git", "add", "scripts/new_tool.py"], cwd=root, check=True)
    with pytest.raises(ValueError, match="inventory import distribution mapping coverage differs"):
        check_import_coverage(record, root)


@pytest.mark.parametrize("field", ["noncanonical", "undeclared_distribution"])
def test_import_mapping_rejects_noncanonical_or_undeclared_distributions(
    import_snapshot: tuple[Path, dict[str, Any]], field: str
) -> None:
    root, record = import_snapshot
    record["import_root_distributions"]["numpy"] = ["NumPy"] if field == "noncanonical" else ["not-a-row"]
    with pytest.raises(ValueError, match="inventory import distribution mapping is not normalized"):
        check_import_coverage(record, root)


def test_regeneration_rejects_noncanonical_prior_mapping(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    prior = retained_inventory()
    prior["import_root_distributions"]["numpy"] = ["NumPy"]
    path = tmp_path / "libraries.json"
    path.write_text(json.dumps(prior))
    monkeypatch.setattr(registry, "tracked_imports", lambda root: ({"example.py": ["numpy"]}, set()))
    monkeypatch.setattr(sys, "argv", ["hypercomplex_libraries.py", "--out", str(tmp_path)])
    with pytest.raises(ValueError, match="inventory import distribution mapping is not normalized"):
        main()
    if json.loads(path.read_text()) != prior:
        raise AssertionError("invalid regeneration replaced the prior mapping")


def test_regeneration_and_check_each_scan_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scans: list[Path] = []

    def scan(root: Path) -> tuple[dict[str, list[str]], set[str]]:
        scans.append(root)
        return {"example.py": ["numpy" if len(scans) == 1 else "new_dependency"]}, set()

    monkeypatch.setattr(registry, "tracked_imports", scan)
    args = ["hypercomplex_libraries.py", "--out", str(tmp_path)]
    monkeypatch.setattr(sys, "argv", args)
    if main() or scans != [ROOT]:
        raise AssertionError("regeneration must validate its own import snapshot")
    monkeypatch.setattr(sys, "argv", [*args, "--check"])
    with pytest.raises(ValueError, match="inventory import distribution mapping coverage differs"):
        main()
    if scans != [ROOT, ROOT]:
        raise AssertionError("check must read the live tree once")


def test_regeneration_under_a_narrower_interpreter_keeps_the_retained_role() -> None:
    retained = "SDK/environment infrastructure: Model Context Protocol SDK"
    if row_role("example-dist", None, "Environment support dependency", {}, retained) != retained:
        raise AssertionError("an unobserved distribution lost its retained role")
    observed = row_role("example-dist", "Newer summary", "Environment support dependency", {}, retained)
    if observed != "SDK/environment infrastructure: Newer summary":
        raise AssertionError("an installed distribution must take its observed summary")
    if row_role("example-dist", None, "Fallback", {}, None) != "SDK/environment infrastructure: Fallback":
        raise AssertionError("a new unobserved distribution takes the fallback summary")
    if row_role("example-dist", None, "Fallback", {"example-dist": "Authored"}, retained) != "Authored":
        raise AssertionError("a documentary role outranks the retained one")


# The retained inventory against the tree. The importing files and unresolved roots are computed from
# git ls-files and each file's AST at check time, so only the import-root mapping (an observation of
# installed distributions) is retained; an import of a root the mapping lacks fails until the mapping
# gains the root, which an interpreter that holds the distribution adds.
REGENERATE = (
    'GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" scripts/hypercomplex_libraries.py '
    "--out docs/state/hypercomplex-libraries, with $PYTHON the interpreter that holds the new distribution"
)


def retained_inventory() -> dict[str, Any]:
    return json.loads((ROOT / "docs/state/hypercomplex-libraries/libraries.json").read_text())


# The parse of every runtime file splits into SHARDS cases so the xdist pool spreads it under the per-test budget.
SHARDS = 8


@pytest.mark.parametrize("shard", range(SHARDS))
def test_retained_inventory_maps_every_tracked_import_root(shard: int) -> None:
    record = retained_inventory()
    runtime_files, local_modules = tracked_sources(ROOT)
    roots = dict(ordered_map(_file_imports, [(str(ROOT), name) for name in runtime_files[shard::SHARDS]]))
    try:
        check_import_projection(record, roots, local_modules)
    except ValueError as error:
        missing = sorted(external_roots(roots, local_modules) - set(record["import_root_distributions"]))
        raise ValueError(f"{error}: unmapped roots {', '.join(missing)}; regenerate with {REGENERATE}") from error
    imports, _ = project_imports(roots, local_modules, record["import_root_distributions"])
    rows = {row["distribution"] for row in record["libraries"]}
    if not set(imports) <= rows:
        raise ValueError(f"imported distributions without a register row: {sorted(set(imports) - rows)}")
