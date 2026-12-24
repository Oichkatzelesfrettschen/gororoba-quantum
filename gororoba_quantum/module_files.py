"""The repository files that an import statement may run, for tools that hash, bind or bundle a module's sources.

A tool that maps an import to one flat file misses packages: importing a.b runs a/__init__.py before a/b.py, and
"from a import b" names either a binding of a or its submodule a/b.py. The search follows the path finder: along the
import directories the first regular package or module of a name wins, a namespace directory counts only when no
directory holds one, and within one directory a package shadows a module of the same name. Where the source alone
leaves open whether a file runs, the file is named: a submodule its package may shadow by a binding, every module of
a star-imported package, an import inside a function or under TYPE_CHECKING. importlib.import_module calls and
module __getattr__ hooks stay outside the static read, and so does an __all__ entry with a dot. The import
directories are disjoint and hold no symbolic link.
"""

from __future__ import annotations

import ast
from collections.abc import Sequence
from pathlib import Path


def package_parts(path: Path, directories: Sequence[Path]) -> tuple[str, ...]:
    """The package that holds a file, as its path below the import directory; empty for a flat module or a file
    outside every directory."""
    resolved = path.resolve()
    for directory in directories:
        if resolved.is_relative_to(directory.resolve()):
            return resolved.relative_to(directory.resolve()).parent.parts
    return ()


def _locate(name: str, places: Sequence[Path]) -> tuple[list[Path], list[Path] | None]:
    """The file that one name of a package level runs and the directories its submodules are searched in, which is
    None for a module; ([], None) when no place holds the name."""
    portions: list[Path] = []
    for place in places:
        if (place / name / "__init__.py").is_file():
            return [place / name / "__init__.py"], [place / name]
        if (place / f"{name}.py").is_file():
            return [place / f"{name}.py"], None
        if (place / name).is_dir():
            portions.append(place / name)
    return [], portions or None


def module_files(name: str, directories: Sequence[Path]) -> list[Path]:
    """The files that importing a dotted name runs, each package initializer on its way included; empty when the
    import directories hold no part of it. A last component "*" names every module directly in the package."""
    found: list[Path] = []
    places: list[Path] | None = [directory.resolve() for directory in directories]
    for part in name.split("."):
        if places is None:
            return found
        if part == "*":
            return found + [path for place in places for path in (*place.glob("*.py"), *place.glob("*/__init__.py"))]
        files, places = _locate(part, places)
        found += files
    return found


def imported_names(node: ast.AST, package: Sequence[str] = ()) -> list[str]:
    """The absolute dotted names one statement of a module in package may load: for "from M import NAME", M and
    M.NAME, of which module_files resolves the second only when it is a submodule; empty for any other node and for
    a relative import above the top-level package, which fails in Python."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if not isinstance(node, ast.ImportFrom) or node.level > len(package):
        return []
    anchor = package[: len(package) + 1 - node.level] if node.level else ()
    prefix = ".".join([*anchor, *([node.module] if node.module else [])])
    return [prefix, *(f"{prefix}.{alias.name}" for alias in node.names)]


def imported_files(path: Path, directories: Sequence[Path]) -> set[Path]:
    """The files that the import statements of one source may run directly, at any nesting."""
    package = package_parts(path, directories)
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names = {name for node in ast.walk(tree) for name in imported_names(node, package)}
    return {found for name in names for found in module_files(name, directories)}


def entry_files(path: Path, directories: Sequence[Path]) -> list[Path]:
    """The package initializers that importing a module at path by its dotted name runs before the module itself."""
    package = package_parts(path, directories)
    return module_files(".".join(package), directories) if package else []
