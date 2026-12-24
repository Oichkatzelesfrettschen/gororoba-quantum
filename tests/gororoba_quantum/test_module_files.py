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
        ("from pack import *", {"pack/__init__.py"}),
        ("def late():\n    import pack.part", {"pack/__init__.py", "pack/part.py"}),
        ("import json", set()),
    ],
)
def test_an_import_names_every_file_it_runs(tmp_path: Path, statement: str, expected: set[str]) -> None:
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


# Each layout: files under two import directories d0 and d1 (d0 first on sys.path), and the statement of the entry
# d0/entry.py. The oracle runs the statement in a fresh interpreter and lists the repository files sys.modules holds.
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
LAYOUTS = {
    "a regular package after a namespace directory": (
        {"d0/a/b.py": "", "d1/a/__init__.py": "", "d1/a/b.py": ""},
        "import a.b",
    ),
    "a package shadows a module in one directory": ({"d0/a.py": "", "d0/a/__init__.py": ""}, "import a"),
    "a module shadows a namespace directory": ({"d0/a.py": "", "d0/a/b.py": ""}, "import a"),
    "a binding shadows a submodule": ({"d0/a/__init__.py": "b = 1\n", "d0/a/b.py": ""}, "from a import b"),
    "an unbound name loads the submodule": ({"d0/a/__init__.py": "", "d0/a/b.py": ""}, "from a import b"),
    "a namespace package's submodule": ({"d0/a/b.py": ""}, "from a import b"),
    "a submodule of a module": ({"d0/a.py": "b = 1\n", "d0/a/b.py": ""}, "from a import b"),
    "a type-checking import": ({"d0/a.py": ""}, "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import a"),
    "its else branch": (
        {"d0/a.py": ""},
        "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    pass\nelse:\n    import a",
    ),
}


@pytest.mark.parametrize("case", list(LAYOUTS))
def test_the_resolver_names_the_files_python_loads(tmp_path: Path, case: str) -> None:
    files, statement = LAYOUTS[case]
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
        for path in module_files.imported_files(tmp_path / "d0/entry.py", directories)
    }
    _expect(found == loaded, f"{case}: Python loads {sorted(loaded)}, the resolver names {sorted(found)}")


def test_a_relative_path_and_an_import_above_the_top_package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("a/__init__.py", "a/b/__init__.py", "a/b/z.py", "x.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("")
    (tmp_path / "a/b/y.py").write_text("from . import z\nfrom .... import x\n")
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
