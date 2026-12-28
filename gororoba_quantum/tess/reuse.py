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


def _own_modules(name: str, seen: dict[str, bytes]) -> None:
    """Collect the source of a module and of each module of this repository that it holds, at any depth."""
    module = sys.modules.get(name)
    path = getattr(module, "__file__", None)
    if name in seen or path is None or "site-packages" in path or not Path(path).resolve().is_relative_to(ROOT):
        return
    seen[name] = Path(path).read_bytes()
    for value in list(vars(module).values()):
        inner = value.__name__ if inspect.ismodule(value) else getattr(value, "__module__", None)
        if isinstance(inner, str):
            _own_modules(inner, seen)


@functools.cache
def source(function: Callable[..., Any]) -> str:
    """Digest of the function's module, of the repository's modules it reaches, and of the array libraries' versions.

    Read once a process: code edited while a process runs belongs to the next one."""
    path = inspect.getsourcefile(function)
    if path is None:
        raise ValueError(f"no source file for {function!r}")
    seen = {"": Path(path).read_bytes()}
    _own_modules(function.__module__, seen)
    versions = [(name, metadata.version(name)) for name in LIBRARIES if importlib.util.find_spec(name)]
    return hashlib.sha256(repr((sorted(seen.items()), versions, function.__qualname__)).encode()).hexdigest()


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
        np.lib.format.read_magic(f)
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
