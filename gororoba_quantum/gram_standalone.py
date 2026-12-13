"""Score one independent 512-shot Kingston job after acquisition checks."""

from __future__ import annotations

from typing import Any

import numpy as np

import gram_archive
import parallel
from gram_decoder import RULES, decode, require
from pathion_gram_moment_tower import aligned, basis_blocks

SHOTS = 512


def readout_diagnostics(words: np.ndarray, prepared: int) -> dict[str, Any]:
    """Return exact pair and stored-order contrasts for any-bit assignment errors."""
    errors = (words != prepared).astype(np.int64)
    totals = errors.sum(axis=1)
    numerator = SHOTS * (errors @ errors.T) - np.outer(totals, totals)
    half = SHOTS // 2
    return dict(
        errors=totals.tolist(),
        covariance_numerator=numerator.tolist(),
        late_minus_early=(errors[:, half:].sum(axis=1) - errors[:, :half].sum(axis=1)).tolist(),
    )


def replacements(agreement: int, vote: int, sign: int) -> tuple[int, int]:
    """Fewest arbitrary word substitutions that defeat each strict correct sign."""
    return max(0, (sign * agreement + 3) // 4), max(0, (sign * vote + 1) // 2)


def score_site(item: tuple[list[int], dict[str, np.ndarray]]) -> tuple[dict[str, Any], dict[str, int], int, int]:
    """Decode one placement without consulting any other site's outcomes."""
    layout, samples = item
    blocks = basis_blocks()
    failures = dict.fromkeys(RULES, 0)
    deferred = wrong = 0
    low, high = (samples[f"gram_readout_{bit}"] for bit in range(2))
    contrasts = [int(((high >> k) & 1).sum()) - int(((low >> k) & 1).sum()) for k in range(4)]
    first_counts = {b.name: int((samples[b.name + "_p1"] < 4).sum()) for b in blocks}
    first = sum(first_counts.values())
    total = len(blocks) * SHOTS
    healthy = min(contrasts) * 5 >= 4 * SHOTS and 2 * total <= 5 * first <= 3 * total
    patterns = {}
    for block in blocks:
        words = samples[block.name + "_p2"]
        result = decode(np.bincount(words.astype(np.int64), minlength=16).tolist())
        sign = 1 if aligned(block) else -1
        for rule, value in zip(RULES, result.scores, strict=True):
            failures[rule] += int(sign * value <= 0)
        _, agreement, vote = result.scores
        deferred += int(agreement * vote <= 0)
        wrong += int(agreement * sign < 0 and vote * sign < 0)
        halves = [
            decode(np.bincount(chunk.astype(np.int64), minlength=16).tolist()).scores for chunk in np.split(words, 2)
        ]
        patterns[block.name] = dict(
            sign=sign,
            scores=result.scores,
            abstentions=result.abstentions,
            first=first_counts[block.name],
            halves=halves,
            replacements=replacements(agreement, vote, sign),
        )
    return (
        dict(layout=layout, assignment=contrasts, first=first, healthy=healthy, patterns=patterns),
        failures,
        deferred,
        wrong,
    )


def evaluate(archive: gram_archive.Archive) -> dict[str, Any]:
    """Retain every site, including failures on a void acquisition."""
    sites = len(archive.layouts)
    blocks = basis_blocks()
    expected = {b.name + suffix for b in blocks for suffix in ("_p1", "_p2")}
    expected.update(["gram_readout_0", "gram_readout_1"])
    samples = archive.samples
    require(
        archive.backend == "ibm_kingston"
        and archive.transfer
        and archive.shots == SHOTS
        and 8 <= sites <= 39
        and samples.keys() == expected,
        "wrong acquisition",
    )
    for words in samples.values():
        require(
            words.shape == (sites, SHOTS)
            and words.dtype.kind in "iu"
            and int(words.min()) >= 0
            and int(words.max()) < 16,
            "invalid samples",
        )
    diagnostics = [readout_diagnostics(samples[f"gram_readout_{bit}"], 15 * bit) for bit in (0, 1)]
    items = [(layout, {name: words[j] for name, words in samples.items()}) for j, layout in enumerate(archive.layouts)]
    results = parallel.ordered_map(score_site, items, min_items=2)
    rows = [row for row, _, _, _ in results]
    failures = {rule: sum(counts[rule] for _, counts, _, _ in results) for rule in RULES}
    deferred = sum(value for _, _, value, _ in results)
    wrong = sum(value for _, _, _, value in results)
    status = "fail" if failures["agreement"] or failures["vote"] else "pass"
    healthy = all(row["healthy"] for row in rows)
    return dict(
        readout=diagnostics,
        status=status if healthy else "void",
        parity=status,
        healthy=healthy,
        job=archive.job,
        digests=archive.digests,
        shots=SHOTS,
        rules=RULES,
        failures=failures,
        deferred=deferred,
        wrong_accepted=wrong,
        sites=rows,
    )
