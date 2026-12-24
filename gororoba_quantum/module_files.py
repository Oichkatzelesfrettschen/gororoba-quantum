"""The repository files that an import statement runs, for tools that hash, bind or bundle a module's sources.

A tool that maps an import to one flat file misses packages: importing a.b runs a/__init__.py before a/b.py, and
"from a import b" names either a binding of a or its submodule a/b.py.
"""

from __future__ import annotations

import ast
from collections.abc import Sequence
from pathlib import Path


def package_parts(path: Path, directories: Sequence[Path]) -> tuple[str, ...]:
    """The package that holds a file, as its path below the import directory; empty for a flat module or a file
    outside every directory."""
    for directory in directories:
        if path.is_relative_to(directory):
            return path.relative_to(directory).parent.parts
    return ()


def imported_names(node: ast.AST, package: Sequence[str] = ()) -> list[str]:
    """The absolute dotted names one statement of a module in package may load; empty for any other node. The last
    component of a "from" import may be a binding, which module_files then resolves to no file."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if not isinstance(node, ast.ImportFrom):
        return []
    anchor = package[: len(package) + 1 - node.level] if node.level else ()
    prefix = [*anchor, *([node.module] if node.module else [])]
    return [".".join([*prefix, alias.name]) for alias in node.names]


def module_files(name: str, directories: Sequence[Path]) -> list[Path]:
    """The files that importing a dotted name runs, from the first import directory that holds its top component."""
    parts = name.split(".")
    for directory in directories:
        stems = [directory.joinpath(*parts[:depth]) for depth in range(1, len(parts) + 1)]
        candidates = [path for stem in stems for path in (stem / "__init__.py", stem.with_name(f"{stem.name}.py"))]
        found = [path for path in candidates if path.is_file()]
        if found:
            return found
    return []


def imported_files(path: Path, directories: Sequence[Path]) -> set[Path]:
    """The files that the import statements of one source run directly, at any nesting."""
    package = package_parts(path, directories)
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names = {name for node in ast.walk(tree) for name in imported_names(node, package)}
    return {found for name in names for found in module_files(name, directories)}
