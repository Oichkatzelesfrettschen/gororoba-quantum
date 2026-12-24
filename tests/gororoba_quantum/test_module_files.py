"""The import resolver behind the approval closures, the Kaggle bundles and the experiment source manifest names
every repository file that Python loads, package initializers and submodules included.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import kaggle_run
import pytest

import module_files
import qpu_planning

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "gororoba_quantum"
FACTORING = {f"gororoba_quantum/factoring/{name}.py" for name in ("__init__", "core", "order_finding")}
# Loads one module and prints the repository files that sys.modules then holds.
LOADER = """
import importlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path[:0] = [str(root / "gororoba_quantum"), str(root / "scripts")]
importlib.import_module(sys.argv[2])
files = {Path(module.__file__).resolve() for module in list(sys.modules.values()) if getattr(module, "__file__", None)}
print(json.dumps(sorted(path.relative_to(root).as_posix() for path in files if path.is_relative_to(root))))
"""


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


@pytest.mark.parametrize(
    ("statement", "expected"),
    [
        ("import flat", {"flat.py"}),
        ("import pack.part", {"pack/__init__.py", "pack/part.py"}),
        ("from pack import part", {"pack/__init__.py", "pack/part.py"}),
        ("from pack import VALUE", {"pack/__init__.py"}),
        ("from pack.part import VALUE", {"pack/__init__.py", "pack/part.py"}),
        ("from pack import *", {"pack/__init__.py", "pack/part.py", "pack/other.py"}),
        ("def late():\n    import pack.part", {"pack/__init__.py", "pack/part.py"}),
        ("import json", set()),
    ],
)
def test_an_import_names_every_file_it_may_run(tmp_path: Path, statement: str, expected: set[str]) -> None:
    (tmp_path / "pack").mkdir()
    for name in ("flat.py", "pack/__init__.py", "pack/part.py", "pack/other.py"):
        (tmp_path / name).write_text("VALUE = 1\n")
    entry = tmp_path / "entry.py"
    entry.write_text(statement + "\n")
    found = {path.relative_to(tmp_path).as_posix() for path in module_files.imported_files(entry, (tmp_path,))}
    _expect(found == expected, f"{statement!r} resolves to {sorted(found)}")
    (tmp_path / "pack/other.py").write_text("from . import part\nfrom .part import VALUE\n")
    relative = module_files.imported_files(tmp_path / "pack/other.py", (tmp_path,))
    _expect(tmp_path / "pack/part.py" in relative, f"a relative import resolves to {relative}")


@pytest.mark.parametrize("module", ["correction_circuits", "factoring.hybrid_shor"])
def test_the_bundle_holds_every_file_python_loads(module: str) -> None:
    command = [sys.executable, "-c", LOADER, str(ROOT), module]
    loaded = set(json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout))
    _expect(FACTORING <= loaded, f"{module} loads {sorted(loaded)}")
    entry = PACKAGE.joinpath(*module.split(".")).with_suffix(".py")
    bundled = {path.relative_to(ROOT).as_posix() for path in kaggle_run.import_closure(entry)}
    _expect(loaded <= bundled, f"the bundle lacks {sorted(loaded - bundled)}")


# Each layout: files under two import directories d0 and d1 (d0 first on sys.path), the statement of the entry
# d0/entry.py, and the files the closure names although Python leaves them out. The oracle runs the statement in a fresh
# interpreter and lists the repository files sys.modules holds.
ORACLE = """
import importlib.util, json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path[:0] = [str(root / "d0"), str(root / "d1")]
spec = importlib.util.spec_from_file_location("entry", root / "d0" / "entry.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
files = {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None)}
print(json.dumps(sorted(p.relative_to(root).as_posix() for p in files if p.is_relative_to(root))))
"""
TYPED = "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n"
LAYOUTS: dict[str, tuple[dict[str, str], str, set[str]]] = {
    "a regular package after a namespace directory": (
        {"d0/a/b.py": "", "d1/a/__init__.py": "", "d1/a/b.py": ""},
        "import a.b",
        set(),
    ),
    "a package shadows a module in one directory": ({"d0/a.py": "", "d0/a/__init__.py": ""}, "import a", set()),
    "a module shadows a namespace directory": ({"d0/a.py": "", "d0/a/b.py": ""}, "import a", set()),
    "a submodule of a module": ({"d0/a.py": "b = 1\n", "d0/a/b.py": ""}, "from a import b", set()),
    "an unbound name loads the submodule": ({"d0/a/__init__.py": "", "d0/a/b.py": ""}, "from a import b", set()),
    "a namespace package's submodule": ({"d0/a/b.py": ""}, "from a import b", set()),
    "an initializer imports its submodule": (
        {"d0/a/__init__.py": "from . import b\n", "d0/a/b.py": ""},
        "from a import b",
        set(),
    ),
    "a deleted binding": ({"d0/a/__init__.py": "b = 1\ndel b\n", "d0/a/b.py": ""}, "from a import b", set()),
    "a bare annotation": ({"d0/a/__init__.py": "b: int\n", "d0/a/b.py": ""}, "from a import b", set()),
    "a name bound after a circular import": (
        {"d0/a/__init__.py": "from .c import x\nb = 1\n", "d0/a/c.py": "from . import b\nx = 1\n", "d0/a/b.py": ""},
        "import a",
        set(),
    ),
    "a star import that __all__ feeds": (
        {"d0/a/__init__.py": "__all__ = ['b']\n", "d0/a/b.py": "", "d0/a/c.py": ""},
        "from a import *",
        {"d0/a/c.py"},
    ),
    "a binding shadows a submodule": (
        {"d0/a/__init__.py": "b = 1\n", "d0/a/b.py": ""},
        "from a import b",
        {"d0/a/b.py"},
    ),
    "a type-checking import": ({"d0/a.py": ""}, TYPED + "    import a", {"d0/a.py"}),
    "its else branch": ({"d0/a.py": ""}, TYPED + "    pass\nelse:\n    import a", set()),
}


@pytest.mark.parametrize("case", list(LAYOUTS))
def test_the_closure_names_every_file_python_loads(tmp_path: Path, case: str) -> None:
    files, statement, extra = LAYOUTS[case]
    for name, text in {**files, "d0/entry.py": statement + "\n"}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    command = [sys.executable, "-c", ORACLE, str(tmp_path)]
    loaded = set(json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)) - {
        "d0/entry.py"
    }
    directories = (tmp_path / "d0", tmp_path / "d1")
    found = {
        path.relative_to(tmp_path.resolve()).as_posix()
        for path in qpu_planning.scripts_closure(tmp_path / "d0/entry.py", directories)
    } - {"d0/entry.py"}
    _expect(found == loaded | extra, f"{case}: Python loads {sorted(loaded)}, the closure names {sorted(found)}")
    _expect(not loaded & extra, f"{case}: Python loads {sorted(loaded & extra)}, listed as extra")


def test_a_relative_path_and_an_import_above_the_top_package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("a/__init__.py", "a/b/__init__.py", "a/b/z.py", "x.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("")
    (tmp_path / "a/b/y.py").write_text("from . import z\nfrom ...x import w\nfrom .... import x\n")
    monkeypatch.chdir(tmp_path)
    found = {
        path.relative_to(tmp_path.resolve()).as_posix()
        for path in module_files.imported_files(Path("a/b/y.py"), (tmp_path,))
    }
    _expect(found == {"a/__init__.py", "a/b/__init__.py", "a/b/z.py"}, f"a relative path resolves to {sorted(found)}")


@pytest.mark.parametrize("module", ["factoring.core", "tess.paired"])
def test_a_package_entry_bundles_its_initializers(module: str) -> None:
    command = [sys.executable, "-c", LOADER, str(ROOT), module]
    loaded = set(json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout))
    bundled = {
        path.relative_to(ROOT).as_posix()
        for path in kaggle_run.import_closure(PACKAGE.joinpath(*module.split(".")).with_suffix(".py"))
    }
    _expect(loaded <= bundled, f"the bundle of {module} lacks {sorted(loaded - bundled)}")


def test_the_segmented_approval_binds_the_package_files_under_their_paths() -> None:
    bound = set(qpu_planning.segmented_analyzer_closure()["files"])
    _expect(FACTORING <= bound, f"the approval closure lacks {sorted(FACTORING - bound)}")


def test_an_analyzer_inside_a_package_binds_its_initializer_by_any_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "scripts/pack").mkdir(parents=True)
    (tmp_path / "scripts/pack/__init__.py").write_text("")
    (tmp_path / "scripts/pack/analyzer.py").write_text("import pack.analyzer\n")
    monkeypatch.chdir(tmp_path)
    files = qpu_planning.analyzer_closure(Path("scripts/pack/analyzer.py"), (tmp_path / "scripts",))["files"]
    _expect(
        set(files) == {"scripts/pack/__init__.py", "scripts/pack/analyzer.py"}, f"the closure binds {sorted(files)}"
    )


def test_two_closure_files_under_one_key_are_refused(tmp_path: Path) -> None:
    for name, text in {"other/scripts/tool.py": "import tool\n", "scripts/tool.py": ""}.items():
        (tmp_path / name).parent.mkdir(parents=True)
        (tmp_path / name).write_text(text)
    with pytest.raises(ValueError, match="share a key"):
        qpu_planning.analyzer_closure(tmp_path / "other/scripts/tool.py", (tmp_path / "scripts",))


def test_a_kernel_exclusion_names_modules_and_not_attributes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "scripts").mkdir()
    entry = tmp_path / "scripts/quandela_qrng.py"
    entry.write_text("def draw():\n    import qd_platform\n    from helper import qd_platform\n")
    for name in ("helper", "qd_platform"):
        (tmp_path / f"scripts/{name}.py").write_text("qd_platform = 1\n")
    monkeypatch.setattr(kaggle_run, "ROOT", tmp_path)
    names = {path.name for path in kaggle_run.import_closure(entry)}
    _expect(names == {"quandela_qrng.py", "helper.py"}, f"the closure holds {sorted(names)}")
