"""The scorer of the planted chain gives no verdict when its control fails."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/injections-moving-sun"
CHAIN = HERE / "best-member/chain"


def scored(control: Path) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(HERE / "search_chain_score.py"), str(control), str(CHAIN / "bodies.json")]
    return subprocess.run(command, capture_output=True, text=True, check=False)


def test_a_failed_control_ends_the_scoring(tmp_path: Path) -> None:
    good = scored(CHAIN / "control.json")
    if good.returncode or "S0 holds" not in good.stdout or "S5 holds" not in good.stdout:
        raise AssertionError(good.stdout + good.stderr)
    control = json.loads((CHAIN / "control.json").read_text())
    control["control_rows_off"] = [["73-1-4", 0]]
    (tmp_path / "control.json").write_text(json.dumps(control))
    bad = scored(tmp_path / "control.json")
    if not bad.returncode or "S0 FAILS" not in bad.stdout or "S1" in bad.stdout:
        raise AssertionError(bad.stdout + bad.stderr)
