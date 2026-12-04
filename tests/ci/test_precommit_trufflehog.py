"""Contract of ci/precommit_trufflehog.py: reviewed false positives leave the scan, every other path stays."""

from __future__ import annotations

from pathlib import Path

import precommit_trufflehog

ROOT = Path(__file__).resolve().parents[2]


def _expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_listed_paths_leave_and_others_stay() -> None:
    excluded = precommit_trufflehog.patterns("# comment\n^docs/a\\.json$\n\n")
    kept = precommit_trufflehog.kept(["docs/a.json", "docs/a.json.bak", "docs/b.json"], excluded)
    _expect(kept == ["docs/a.json.bak", "docs/b.json"], f"wrong paths kept: {kept}")


def test_the_real_list_compiles_and_names_tracked_files() -> None:
    text = (ROOT / "ci" / "trufflehog-exclude.txt").read_text(encoding="utf-8")
    excluded = precommit_trufflehog.patterns(text)
    _expect(len(excluded) >= 1, "the exclude list is empty")
    _expect(
        precommit_trufflehog.kept(["docs/evidence/lsq_conditioning/padic_witness.json"], excluded) == [],
        "a reviewed false positive is still scanned",
    )
