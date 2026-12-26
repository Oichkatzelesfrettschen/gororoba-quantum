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
from pathlib import Path
from typing import Any

REGISTRY = "docs/state/research_state.json"
RESOLVED = "docs/state/research_state_resolved.json"
SETTLED = frozenset(("established", "withdrawn", "superseded"))


def resolved_path(registry: Path) -> Path:
    """The file of settled claims beside REGISTRY."""
    return registry.with_name(f"{registry.stem}_resolved{registry.suffix}")


def join(document: dict[str, Any], resolved: dict[str, Any], *, filed: bool = True) -> dict[str, Any]:
    """One registry from the parsed files; FILED demands that each claim sits in the file of its status."""
    if set(resolved) != {"schema", "claims"} or resolved["schema"] != document.get("schema"):
        raise ValueError("the resolved registry holds the schema of the open one and claims, nothing else")
    if filed:
        for claims, settled, name in ((document["claims"], False, RESOLVED), (resolved["claims"], True, REGISTRY)):
            for claim in claims:
                if (claim.get("status") in SETTLED) != settled:
                    raise ValueError(
                        f"claim {claim.get('id')} has status {claim.get('status')} and belongs in {name}; "
                        "scripts/research_state.py --write moves it"
                    )
    return {**document, "claims": [*document["claims"], *resolved["claims"]]}


def load(registry: Path, *, filed: bool = True) -> dict[str, Any]:
    """The whole registry whose open file is REGISTRY. A missing resolved file raises."""
    document = json.loads(registry.read_text(encoding="utf-8"))
    return join(document, json.loads(resolved_path(registry).read_text(encoding="utf-8")), filed=filed)


def render(document: dict[str, Any]) -> str:
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def split(registry: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """The open and the resolved document of one registry, each claim in its present order."""
    settled = [claim for claim in registry["claims"] if claim["status"] in SETTLED]
    waiting = [claim for claim in registry["claims"] if claim["status"] not in SETTLED]
    return {**registry, "claims": waiting}, {"schema": registry["schema"], "claims": settled}


def write(registry: Path, document: dict[str, Any]) -> None:
    """Write a whole registry as its two files, for a registry that does not exist yet."""
    waiting, settled = split(document)
    registry.write_text(render(waiting), encoding="utf-8")
    resolved_path(registry).write_text(render(settled), encoding="utf-8")


def file_claims(registry: Path) -> list[str]:
    """Move each claim to the file of its status and return the moved ids. Both files are staged before either is
    replaced, and the file that gains rows is replaced first, so a stop between the two leaves a claim twice, which
    the registry check reports."""
    resolved = resolved_path(registry)
    old_open = json.loads(registry.read_text(encoding="utf-8"))
    old_resolved = json.loads(resolved.read_text(encoding="utf-8"))
    settling = [claim["id"] for claim in old_open["claims"] if claim["status"] in SETTLED]
    reopening = [claim["id"] for claim in old_resolved["claims"] if claim["status"] not in SETTLED]
    if not settling and not reopening:
        return []
    if settling and reopening:
        raise ValueError(f"claims settle ({settling}) and reopen ({reopening}) at once; file one direction first")
    new_open, new_resolved = split(join(old_open, old_resolved, filed=False))
    writes = [(resolved, new_resolved), (registry, new_open)]
    if reopening:
        writes.reverse()
    staged: list[tuple[str, Path]] = []
    try:
        for target, document in writes:
            descriptor, name = tempfile.mkstemp(dir=target.parent, prefix=".registry-", suffix=".tmp")
            staged.append((name, target))
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(render(document))
        for name, target in staged:
            os.replace(name, target)
    finally:
        for name, _ in staged:
            Path(name).unlink(missing_ok=True)
    return settling + reopening
