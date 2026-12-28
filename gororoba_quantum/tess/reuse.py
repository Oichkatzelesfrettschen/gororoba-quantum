"""Keep the matched-filter maps of a stack on disk, so that a second reading of the same images unpacks none of them.

One survey image is a single compressed tile: a reader unpacks all of it for a crop of a thirtieth of its area, and that
costs more than the matched filter. maps() computes each image once and afterwards maps the stored arrays into memory.
A stored result is used only under the same code of this repository, array libraries, image files, place, size and
planted bodies. Stored maps come back read-only.
"""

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
import time
from collections.abc import Callable, Sequence
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

import module_files
import parallel

ROOT = Path(__file__).resolve().parents[2]
LIBRARIES = ("numpy", "scipy", "astropy")
STARTED = time.time_ns()


def folder() -> Path | None:
    """The store, from GOROROBA_MAP_STORE; None turns reuse off."""
    name = os.environ.get("GOROROBA_MAP_STORE")
    return Path(name).expanduser() if name else None


@functools.cache
def _walk(path: Path, places: tuple[Path, ...]) -> list[Path]:
    seen: set[Path] = set()
    waiting = [path, *module_files.entry_files(path, places)]
    while waiting:
        found = waiting.pop()
        if found not in seen:
            seen.add(found)
            waiting += module_files.imported_files(found, places)
    return sorted(seen)


def _files(path: Path) -> list[Path]:
    """A file and every file of this repository that its imports can run, at any depth; read once a process."""
    root = ROOT.resolve()
    places = [place for place in (Path(entry).resolve() for entry in sys.path) if place.is_relative_to(root)]
    return _walk(path.resolve(), tuple(place for place in places if "site-packages" not in place.parts))


def edited(function: Callable[..., Any]) -> bool:
    """Whether a file the function runs changed after this process started, which may then run the older text."""
    path = inspect.getsourcefile(function)
    try:
        return path is None or any(f.stat().st_ctime_ns > STARTED for f in _files(Path(path)))
    except FileNotFoundError:
        return True


@functools.cache
def source(function: Callable[..., Any]) -> str:
    """Digest of the function's file, of the repository's files it imports, and of the versions it runs on.

    Read once a process."""
    path = inspect.getsourcefile(function)
    if path is None:
        raise ValueError(f"no source file for {function!r}")
    root = ROOT.resolve()
    seen = [
        (str(f.relative_to(root)) if f.is_relative_to(root) else f.name, f.read_bytes()) for f in _files(Path(path))
    ]
    versions = [(name, metadata.version(name)) for name in LIBRARIES if importlib.util.find_spec(name)]
    plain = (seen, sys.version, versions, function.__qualname__)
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
        return ("array", repr(value.dtype.descr), value.shape, value.tobytes())
    if isinstance(value, np.generic):
        return _plain(np.asarray(value))
    if isinstance(value, dict):
        return ("dict", sorted(((_plain(k), _plain(v)) for k, v in value.items()), key=repr))
    if isinstance(value, (list, tuple)):
        return (type(value).__name__, [_plain(v) for v in value])
    return (type(value).__name__, repr(value))


def _mapped(path: Path) -> Any:
    """The stored arrays, read-only and mapped without a file held open, so that thousands fit under the limit."""
    with path.open("rb") as f:
        if np.lib.format.read_magic(f) != (1, 0):
            raise ValueError(f"{path.name} is no file this module writes")
        shape, by_column, dtype = np.lib.format.read_array_header_1_0(f)
        if by_column or len(shape) < 2 or shape[0] != 2:
            raise ValueError(f"{path.name} is no file this module writes")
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
    """[function(task) for task in tasks] for a function that returns None or two float32 maps and their mean weight.

    The store stays unused when it is off, and when the code changed after the process started."""
    store = folder()
    if store is None or edited(function):
        return parallel.ordered_map(function, tasks, min_items=2)
    names = [key(function, task, files(task)) for task in tasks]
    paths = [store / name[:2] / name for name in names]
    found = [_load(path) for path in paths]
    missing = [k for k, (held, _) in enumerate(found) if not held]
    parallel.ordered_map(_one, [(function, tasks[k], paths[k]) for k in missing], min_items=2)
    for k in missing:
        found[k] = _load(paths[k])
        if not found[k][0]:
            raise OSError(f"the store lost {paths[k].name} during the run")
    return [result for _, result in found]
