"""The repository files that an import statement runs, for tools that hash, bind or bundle a module's sources.

A tool that maps an import to one flat file misses packages: importing a.b runs a/__init__.py before a/b.py, and
"from a import b" names either a binding of a or its submodule a/b.py. The search follows the path finder: along the
import directories the first regular package or module of a name wins, a namespace directory counts only when no
directory holds one, and within one directory a package shadows a module of the same name.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator, Sequence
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
    import directories hold no part of it."""
    found: list[Path] = []
    places: list[Path] | None = [directory.resolve() for directory in directories]
    for part in name.split("."):
        if places is None:
            return found
        files, places = _locate(part, places)
        if not files and places is None:
            return found
        found += files
    return found


def _bound_names(initializer: Path) -> set[str]:
    """The names a package initializer binds at its top level, which "from package import NAME" reads without
    importing a submodule of that name."""
    bound: set[str] = set()
    for node in ast.parse(initializer.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Import | ast.ImportFrom):
            bound |= {(alias.asname or alias.name).split(".")[0] for alias in node.names}
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            bound.add(node.name)
        elif isinstance(node, ast.Assign | ast.AnnAssign | ast.AugAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            bound |= {leaf.id for target in targets for leaf in ast.walk(target) if isinstance(leaf, ast.Name)}
    return bound


def _type_checking(test: ast.expr) -> bool:
    return (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING") or (
        isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING"
    )


def import_nodes(tree: ast.AST) -> Iterator[ast.Import | ast.ImportFrom]:
    """Every import statement of a module at any nesting, less the body of an "if TYPE_CHECKING:" block, which
    never runs."""
    pending: list[ast.AST] = [tree]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.Import | ast.ImportFrom):
            yield node
        elif isinstance(node, ast.If) and _type_checking(node.test):
            pending.extend(node.orelse)
        else:
            pending.extend(ast.iter_child_nodes(node))


def imported_names(node: ast.AST, package: Sequence[str] = ()) -> list[str]:
    """The absolute dotted names one statement of a module in package may load: for "from M import NAME", M and
    M.NAME, of which module_files resolves the second only when it is a submodule; empty for any other node and for
    a relative import above the top-level package, which fails in Python."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if not isinstance(node, ast.ImportFrom):
        return []
    if node.level > len(package) + 1 or (node.level == len(package) + 1 and not node.module):
        return []
    anchor = list(package[: len(package) + 1 - node.level]) if node.level else []
    prefix = ".".join([*anchor, *([node.module] if node.module else [])])
    return [prefix, *(f"{prefix}.{alias.name}" for alias in node.names if alias.name != "*")]


def statement_files(
    node: ast.Import | ast.ImportFrom, package: Sequence[str], directories: Sequence[Path]
) -> set[Path]:
    """The files one import statement runs. For "from M import NAME", the submodule M.NAME runs only when M is a
    package whose initializer does not bind NAME."""
    names = imported_names(node, package)
    if not isinstance(node, ast.ImportFrom) or not names:
        return {path for name in names for path in module_files(name, directories)}
    prefix, *submodules = names
    base = module_files(prefix, directories)
    initializer = base[-1] if base and base[-1].name == "__init__.py" else None
    bound = _bound_names(initializer) if initializer is not None else set()
    # A module prefix resolves no deeper, so its "submodules" add nothing beyond base.
    return set(base).union(
        *(module_files(submodule, directories) for submodule in submodules if submodule.rsplit(".", 1)[1] not in bound)
    )


def imported_files(path: Path, directories: Sequence[Path]) -> set[Path]:
    """The files that the import statements of one source run directly, at any nesting."""
    package = package_parts(path, directories)
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return {found for node in import_nodes(tree) for found in statement_files(node, package, directories)}


def entry_files(path: Path, directories: Sequence[Path]) -> list[Path]:
    """The package initializers that importing a module at path by its dotted name runs before the module itself."""
    package = package_parts(path, directories)
    return module_files(".".join(package), directories) if package else []
