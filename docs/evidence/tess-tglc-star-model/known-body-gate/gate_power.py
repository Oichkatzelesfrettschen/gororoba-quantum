"""The smallest uniform loss of signal that the gate calls worse on a retained score file.

  gate_power.py SCORES.npz

Each usable body keeps its null scores and loses a share of its score above the null mean; the largest kept share
with the verdict worse is printed. The noise is not drawn again, so a real loss of that size is caught less often."""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3] / "gororoba_quantum"), str(HERE.parent)]

import known_body_scores as kbs  # noqa: E402

from tess.known_body_gate import Forced, judge  # noqa: E402


def degraded(before: dict[str, Forced], kept: float) -> dict[str, Forced]:
    return {
        n: Forced(float(np.mean(f.null)) + kept * (f.score - float(np.mean(f.null))), f.null) for n, f in before.items()
    }


def main() -> None:
    before = kbs.load(Path(sys.argv[1]))["usable"]
    magnitude = {b["name"]: float(b["V"]) for b in kbs.read_bodies()}
    for percent in range(99, 0, -1):
        result = judge(before, degraded(before, percent / 100), magnitude, set(), set())
        if result.verdict == "worse":
            print(f"kept share {percent / 100:.2f}: worse; {'; '.join(result.reasons)}")
            return
        if percent % 10 == 0:
            print(f"kept share {percent / 100:.2f}: {result.verdict}")
    print("no uniform loss is called worse")


if __name__ == "__main__":
    main()
