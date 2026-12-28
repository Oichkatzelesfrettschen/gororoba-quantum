"""Keep the matched-filter maps of a stack on disk, so that a second reading of the same images unpacks none of them.

One survey image is a single compressed tile: a reader unpacks all of it for a crop of a thirtieth of its area, and that
costs more than the matched filter. maps() computes each image once and afterwards maps the stored arrays into memory.
A stored result is used only under the same code of this repository, array libraries, image files, place, size and
planted bodies. Stored maps come back read-only.
"""

import ast
import functools
import hashlib
import importlib.util
import inspect
import math
import mmap
import os
import pickle
import sys
import tempfile
from collections.abc import Callable, Sequence
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

import parallel

ROOT = Path(__file__).resolve().parents[2]
LIBRARIES = ("numpy", "scipy", "astropy")


def folder() -> Path | None:
    """The store, from GOROROBA_MAP_STORE; None turns reuse off."""
    name = os.environ.get("GOROROBA_MAP_STORE")
    return Path(name).expanduser() if name else None


def _origin(name: str) -> Path | None:
    """The file of a module of this repository, or None for any other module."""
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError, AttributeError):
        return None
    if spec is None or not spec.has_location or spec.origin is None:
        return None
    path = Path(spec.origin).resolve()
    return path if path.is_relative_to(ROOT) and "site-packages" not in path.parts and path.is_file() else None


def _read_with_imports(path: Path, package: str, seen: dict[str, bytes]) -> None:
    """Collect a file and each file of this repository that its import statements name, at any depth."""
    label = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name
    if label in seen:
        return
    seen[label] = path.read_bytes()
    for node in ast.walk(ast.parse(seen[label])):
        if isinstance(node, ast.Import):
            wanted = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = importlib.util.resolve_name("." * node.level + (node.module or ""), package or None)
            wanted = [base, *(f"{base}.{alias.name}" for alias in node.names)]
        else:
            continue
        for name in wanted:
            parts = name.split(".")
            for depth in range(1, len(parts) + 1):
                inner = ".".join(parts[:depth])
                found = _origin(inner)
                if found is None:
                    break
                is_package = found.name == "__init__.py"
                _read_with_imports(found, inner if is_package else inner.rpartition(".")[0], seen)


@functools.cache
def source(function: Callable[..., Any]) -> str:
    """Digest of the function's file, of the repository's files it imports, and of the versions it runs on.

    Read once a process: code edited while a process runs belongs to the next one."""
    path = inspect.getsourcefile(function)
    if path is None:
        raise ValueError(f"no source file for {function!r}")
    seen: dict[str, bytes] = {}
    package = getattr(sys.modules.get(function.__module__), "__package__", None) or ""
    _read_with_imports(Path(path).resolve(), package, seen)
    versions = [(name, metadata.version(name)) for name in LIBRARIES if importlib.util.find_spec(name)]
    plain = (sorted(seen.items()), sys.version, versions, function.__qualname__)
    return hashlib.sha256(repr(plain).encode()).hexdigest()


def key(function: Callable[..., Any], task: Any, files: Sequence[Path]) -> str:
    """Digest of what decides the result: code, task and the state of each file.

    The time of the last change of the inode is part of the state, and no program can set it back."""
    seen = []
    for file in files:
        try:
            state = file.stat()
            seen.append((str(file), state.st_size, state.st_mtime_ns, state.st_ino, state.st_ctime_ns))
        except FileNotFoundError:
            seen.append((str(file), -1, -1, -1, -1))
    plain = pickle.dumps((source(function), _plain(task), seen), protocol=5)
    return hashlib.sha256(plain).hexdigest()


def _plain(value: Any) -> Any:
    """The value with arrays as bytes and mappings in key order, so that equal tasks pickle alike."""
    if isinstance(value, np.ndarray):
        return ("array", value.dtype.str, value.shape, value.tobytes())
    if isinstance(value, np.generic):
        return _plain(np.asarray(value))
    if isinstance(value, dict):
        return ("dict", [(str(k), _plain(value[k])) for k in sorted(value, key=str)])
    if isinstance(value, (list, tuple)):
        return (type(value).__name__, [_plain(v) for v in value])
    return (type(value).__name__, repr(value))


def _mapped(path: Path) -> Any:
    """The stored arrays, read-only and mapped without a file held open, so that thousands fit under the limit."""
    with path.open("rb") as f:
        if np.lib.format.read_magic(f) != (1, 0):
            raise ValueError(f"{path.name} is no file this module writes")
        shape, _, dtype = np.lib.format.read_array_header_1_0(f)
        start = f.tell()
        pages = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ, trackfd=False)
    return np.frombuffer(pages, dtype, count=math.prod(shape), offset=start).reshape(shape)


def _load(path: Path) -> tuple[bool, Any]:
    """Whether a result is stored, and the result: None, or two arrays mapped from disk and a number."""
    if path.with_suffix(".none").exists():
        return True, None
    try:
        both = _mapped(path.with_suffix(".npy"))
    except (FileNotFoundError, ValueError, EOFError):
        return False, None
    return True, (both[0], both[1], float(both[1].mean()))


def _store(path: Path, result: Any) -> None:
    """Write beside the target and rename, so that a reader or a second writer never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if result is None:
        path.with_suffix(".none").touch()
        return
    both = np.stack(result[:2])
    handle, name = tempfile.mkstemp(dir=path.parent, suffix=".part")
    try:
        with os.fdopen(handle, "wb") as f:
            np.save(f, both)
        Path(name).replace(path.with_suffix(".npy"))
    finally:
        Path(name).unlink(missing_ok=True)


def _one(item: tuple[Callable[..., Any], Any, Path]) -> None:
    function, task, path = item
    _store(path, function(task))


def maps(function: Callable[..., Any], tasks: Sequence[Any], files: Callable[[Any], Sequence[Path]]) -> list[Any]:
    """[function(task) for task in tasks] for a function that returns None or two float32 maps and their mean weight."""
    store = folder()
    if store is None:
        return parallel.ordered_map(function, tasks, min_items=2)
    names = [key(function, task, files(task)) for task in tasks]
    paths = [store / name[:2] / name for name in names]
    missing = [(function, task, path) for task, path in zip(tasks, paths, strict=True) if not _load(path)[0]]
    parallel.ordered_map(_one, missing, min_items=2)
    out = []
    for path in paths:
        held, result = _load(path)
        if not held:
            raise OSError(f"the store lost {path.name} during the run")
        out.append(result)
    return out
