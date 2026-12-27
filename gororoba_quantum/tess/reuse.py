"""Keep the matched-filter maps of a stack on disk, so that a second reading of the same images unpacks none of them.

One survey image is a single compressed tile: a reader unpacks all of it for a crop of a thirtieth of its area, and that
costs more than the matched filter. maps() computes each image once and afterwards maps the stored arrays into memory.
A stored result is used only under the same function source, image files, place, size and planted bodies.
"""

import functools
import hashlib
import inspect
import os
import pickle
import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from gororoba_quantum import parallel


def folder() -> Path | None:
    """The store, from GOROROBA_MAP_STORE; None turns reuse off."""
    name = os.environ.get("GOROROBA_MAP_STORE")
    return Path(name).expanduser() if name else None


@functools.cache
def source(function: Callable[..., Any]) -> str:
    """Digest of the module that holds the function, so that a change of any helper beside it makes a new key."""
    path = inspect.getsourcefile(function)
    if path is None:
        raise ValueError(f"no source file for {function!r}")
    libraries = f"{np.__version__} {function.__qualname__}"
    return hashlib.sha256(Path(path).read_bytes() + libraries.encode()).hexdigest()


def key(function: Callable[..., Any], task: Any, files: Sequence[Path]) -> str:
    """Digest of what decides the result: code, task and, for each file, its name, size and time of change."""
    seen = []
    for file in files:
        try:
            state = file.stat()
            seen.append((file.name, state.st_size, state.st_mtime_ns))
        except FileNotFoundError:
            seen.append((file.name, -1, -1))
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


def _load(path: Path) -> tuple[bool, Any]:
    """Whether a result is stored, and the result: None, or two arrays mapped from disk and a number."""
    if path.with_suffix(".none").exists():
        return True, None
    try:
        both = np.load(path.with_suffix(".npy"), mmap_mode="r")
    except (FileNotFoundError, ValueError, EOFError):
        return False, None
    return True, (both[0], both[1], float(both[1].mean()))


def _store(path: Path, result: Any) -> None:
    """Write beside the target and rename, so that a reader or a second writer never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if result is None:
        path.with_suffix(".none").touch()
        return
    handle, name = tempfile.mkstemp(dir=path.parent, suffix=".part")
    with os.fdopen(handle, "wb") as f:
        np.save(f, np.stack(result[:2]))
    Path(name).replace(path.with_suffix(".npy"))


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
