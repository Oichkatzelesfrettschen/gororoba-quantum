"""The numeric platform a record producer computes on: CPU model, NumPy dispatch targets and OpenBLAS cores.

A float record replays byte for byte only where its dispatch targets and OpenBLAS core match (ci/AGENTS.md,
"On-demand gates"), so a producer writes this beside its record and a replay is routed by it. The fields are the
ones `ci/run_gates.py` prints as its numeric stack, so a gate log and a record compare directly.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from numpy._core._multiarray_umath import __cpu_dispatch__, __cpu_features__
from threadpoolctl import threadpool_info


def cpu_info() -> tuple[str, list[str]]:
    """The model name and the flags of the first processor that /proc/cpuinfo lists; "unknown" and none elsewhere."""
    try:
        lines = Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    model = next((line.split(":", 1)[1].strip() for line in lines if line.startswith("model name")), "unknown")
    flags = next((line.split(":", 1)[1].split() for line in lines if line.startswith("flags")), [])
    return model, flags


def numeric_platform() -> dict[str, Any]:
    model, flags = cpu_info()
    blas = [
        {
            "core": item.get("architecture"),
            "library": os.path.basename(item["filepath"]),
            "version": item.get("version"),
        }
        for item in threadpool_info()
        if item.get("internal_api") == "openblas"
    ]
    return {
        "avx512f": "avx512f" in flags,
        "cpu": model,
        "numpy_dispatch": [name for name in __cpu_dispatch__ if __cpu_features__.get(name)],
        "openblas": sorted(blas, key=lambda item: (str(item["library"]), str(item["version"]))),
    }


def sidecar(record: Path) -> Path:
    """The platform file beside a record: response.json gives response.platform.json."""
    return record.with_name(record.stem + ".platform.json")


def serialized() -> str:
    return json.dumps(numeric_platform(), indent=1, sort_keys=True) + "\n"


def mismatch_detail(record: Path) -> str:
    """The recorded platform beside the running one, for the message of a failed byte comparison."""
    path = sidecar(record)
    recorded = json.dumps(json.loads(path.read_text(encoding="utf-8")), sort_keys=True) if path.exists() else "absent"
    return f"recorded platform {recorded}; running platform {json.dumps(numeric_platform(), sort_keys=True)}"
