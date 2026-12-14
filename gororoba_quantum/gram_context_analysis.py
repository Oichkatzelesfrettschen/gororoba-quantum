"""Estimate the fixed Kingston contrasts without treating co-measured wires as independent."""

from fractions import Fraction
from typing import Any

import numpy as np

import gram_context as context
import gram_retention as retention
from gram_contrasts import error_cells, interval
from gram_decoder import WALSH, require

VIEWS = ("target", "read", "joint", "reference", "paired")


def marginal(hist: dict[str, np.ndarray], view: str, task: str) -> np.ndarray:
    key = ("joint" if view == "paired" else view) + "_" + task
    row = hist[key]
    return row.reshape(16, 16).sum(axis=1 if view == "paired" else 0) if row.size == 256 else row


def analyze(hist: dict[str, np.ndarray]) -> dict[str, Any]:
    n = context.SHOTS
    members = context.group().members
    require(set(hist) == {m.name for m in members}, "roster")
    for member in members:
        row = hist[member.name]
        require(
            row.shape == member.ideal.shape
            and row.dtype == np.int64
            and bool(np.all((0 <= row) & (row <= n)))
            and int(row.sum()) == n,
            "counts",
        )
    out: dict[str, Any] = {}
    effects: dict[str, dict[str, int]] = {}
    blocks = {retention.coordinates(b): b for b in retention.tower.basis_blocks()}
    common = np.array(WALSH[5]) + WALSH[9]

    def add(key: str, value: int, scale: int, norm: Fraction) -> None:
        tail = 5 if key in ("joint_minus", "joint_interaction") else 9
        effects[key] = interval(value, scale, norm, n, Fraction(tail))

    for view in VIEWS:
        controls = [
            np.stack([marginal(hist, view, prefix + retention.preparation(j)) for j in range(16)])
            for prefix in (("", "xx_") if view in ("target", "joint") else ("",))
        ]
        assignment: list[int] = []
        for table in controls:
            diff = table[15] - table[0]
            assignment.extend(int(diff @ ((np.arange(16) >> k) & 1)) for k in range(4))
        response = []
        for i, table in enumerate(controls):
            cells = error_cells(table, n)
            _, d, s, _ = map(int, cells[0] - cells[1])
            response.append(cells.tolist())
            name = view + ("_xx" if i else "")
            for label, total in (("selector", 2 * s), ("data", 2 * d), ("product", 2 * (s + d))):
                add(f"{name}_{label}", total, 8 * n, Fraction(1, 4))
        signed = []
        for phase, z in (("minus", -1j), ("plus", 1j)):
            sums = []
            for dsign in (1, -1):
                block = blocks[z, dsign, True]
                sums.append(int(marginal(hist, view, block.name + "_comp") @ common) // 2)
                sign = retention.gram_phase.witness(block)[2]
                signed.append(int(marginal(hist, view, block.name + "_rot") @ WALSH[5]) * sign)
            add(f"{view}_{phase}", sums[0] - sums[1], n, Fraction(2))
        add(view + "_interaction", effects[view + "_minus"]["total"] - effects[view + "_plus"]["total"], n, Fraction(4))
        add(view + "_rotated", sum(signed), 4 * n, Fraction(1, 4))
        out[view] = dict(assignment=assignment, cells=response, signed=signed)
    for x, y in (
        ("joint", "target"),
        ("read", "target"),
        ("joint", "read"),
        ("paired", "reference"),
        ("target_xx", "target"),
        ("joint_xx", "joint"),
    ):
        for label in (
            ("selector", "product") if x.endswith("_xx") else ("selector", "product", "rotated", "minus", "interaction")
        ):
            a, b = effects[x + "_" + label], effects[y + "_" + label]
            norm = {"minus": Fraction(4), "interaction": Fraction(8)}.get(label, Fraction(1, 2))
            add(f"{x}_vs_{y}_{label}", a["total"] - b["total"], a["denominator"], norm)
    require(len(effects) == 65, "contrast family")
    minimum_correct = {}
    for name in ("target", "joint", "read", "reference", "paired", "target_xx", "joint_xx", "paired_xx"):
        view = name.removesuffix("_xx")
        prefix = "xx_" if name.endswith("_xx") else ""
        rows = [marginal(hist, view, prefix + retention.preparation(j)) for j in range(16)]
        minimum_correct[name] = min(
            int(row[((np.arange(16) ^ j) & (1 << k)) == 0].sum()) for j, row in enumerate(rows) for k in range(4)
        )
    paired_echo = [marginal(hist, "paired", "xx_" + retention.preparation(j)) for j in (0, 15)]
    paired_assignment = [int((paired_echo[1] - paired_echo[0]) @ ((np.arange(16) >> k) & 1)) for k in range(4)]
    minimum_correct["idle_spectator"] = min(
        int(row.reshape(16, 16)[0].sum()) for key, row in hist.items() if key.startswith("read_")
    )
    healthy = all(5 * min(row["assignment"]) >= 4 * n for row in out.values())
    healthy = healthy and 5 * min(paired_assignment) >= 4 * n and 4 * min(minimum_correct.values()) >= 3 * n
    small = {
        k: 20 * max(abs(v["lower"]), abs(v["upper"])) < v["denominator"]
        for k, v in effects.items()
        if "_vs_" in k and k.endswith(("_selector", "_product"))
    }
    read_pattern = (
        effects["read_vs_target_selector"]["lower"] > 0
        and small["joint_vs_read_selector"]
        and small["paired_vs_reference_selector"]
    )
    return dict(
        health="pass" if healthy else "void",
        minimum_correct=minimum_correct,
        paired_xx_assignment=paired_assignment,
        views=out,
        effects=effects,
        inside_five_percent=small if healthy else {},
        measurement_pattern=read_pattern if healthy else None,
        directions={
            k: ("positive" if v["lower"] > 0 else "negative" if v["upper"] < 0 else "unresolved")
            for k, v in effects.items()
        }
        if healthy
        else {},
    )
