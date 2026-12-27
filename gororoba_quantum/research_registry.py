"""Read the research-state registry, which two files hold.

docs/state/research_state.json holds the acquisitions and every claim that still waits on work: proposed, open and
exploratory. docs/state/research_state_resolved.json holds the settled claims: established, withdrawn and superseded.
`load` joins them, so a reader sees one registry whichever file holds a claim. A claim whose status changes moves:
`scripts/research_state.py --write` files it.
"""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

REGISTRY = "docs/state/research_state.json"
RESOLVED = "docs/state/research_state_resolved.json"
SETTLED = frozenset(("established", "withdrawn", "superseded"))


def resolved_path(registry: Path) -> Path:
    """The file of settled claims beside REGISTRY."""
    return registry.with_name(f"{registry.stem}_resolved{registry.suffix}")


def join(document: dict[str, Any], resolved: dict[str, Any]) -> dict[str, Any]:
    """One registry from the parsed files; each claim sits once, in the file of its status."""
    if set(resolved) != {"schema", "claims"} or resolved["schema"] != document.get("schema"):
        raise ValueError("the resolved registry holds the schema of the open one and claims, nothing else")
    seen: set[str] = set()
    for claims, settled, name in ((document["claims"], False, RESOLVED), (resolved["claims"], True, REGISTRY)):
        for claim in claims:
            if (claim.get("status") in SETTLED) != settled:
                raise ValueError(
                    f"claim {claim.get('id')} has status {claim.get('status')} and belongs in {name}; "
                    "scripts/research_state.py --write moves it"
                )
            if claim["id"] in seen:
                raise ValueError(f"claim {claim['id']} appears twice in the registry")
            seen.add(claim["id"])
    return {**document, "claims": [*document["claims"], *resolved["claims"]]}


def load(registry: Path) -> dict[str, Any]:
    """The whole registry whose open file is REGISTRY. A missing resolved file raises."""
    document = json.loads(registry.read_text(encoding="utf-8"))
    return join(document, json.loads(resolved_path(registry).read_text(encoding="utf-8")))


def render(document: dict[str, Any]) -> str:
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def write(registry: Path, document: dict[str, Any]) -> None:
    """Write a whole registry as its two files, each claim in its present order."""
    settled = [claim for claim in document["claims"] if claim["status"] in SETTLED]
    waiting = [claim for claim in document["claims"] if claim["status"] not in SETTLED]
    registry.write_text(render({**document, "claims": waiting}), encoding="utf-8")
    resolved_path(registry).write_text(render({"schema": document["schema"], "claims": settled}), encoding="utf-8")


def _replace(path: Path, document: dict[str, Any]) -> None:
    descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".registry-", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(render(document))
        os.chmod(name, path.stat().st_mode & 0o777)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def file_claims(registry: Path, check: Callable[[dict[str, Any]], None]) -> list[str]:
    """Move each claim to the file of its status and return the moved ids. CHECK sees the whole registry first and
    raises on one that must not be written. The file that gains a claim is replaced first, so a stop leaves the claim
    in both files and the next call finishes the move."""
    moved: list[str] = []
    resolved = resolved_path(registry)
    document = json.loads(registry.read_text(encoding="utf-8"))
    settled = json.loads(resolved.read_text(encoding="utf-8"))["claims"]
    if all(claim["status"] not in SETTLED for claim in document["claims"]) and all(
        claim["status"] in SETTLED for claim in settled
    ):
        return moved
    whole: dict[str, dict[str, Any]] = {}
    for claim in [*document["claims"], *settled]:
        if whole.setdefault(claim["id"], claim) != claim:
            raise ValueError(f"claim {claim['id']} differs between the two files; keep one of them")
    check({**document, "claims": list(whole.values())})
    for source, target, settling in ((registry, resolved, True), (resolved, registry, False)):
        old = json.loads(source.read_text(encoding="utf-8"))
        moving = [claim for claim in old["claims"] if (claim["status"] in SETTLED) == settling]
        if not moving:
            continue
        gaining = json.loads(target.read_text(encoding="utf-8"))
        held = [claim["id"] for claim in gaining["claims"]]
        gaining["claims"] += [claim for claim in moving if claim["id"] not in held]
        _replace(target, gaining)
        _replace(source, {**old, "claims": [claim for claim in old["claims"] if claim not in moving]})
        moved += [claim["id"] for claim in moving]
    return moved
