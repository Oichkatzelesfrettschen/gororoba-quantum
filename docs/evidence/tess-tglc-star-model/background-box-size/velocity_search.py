"""Blind five-pixel recovery on a balanced residual-motion schedule."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import background_box_size as boxes
import blind_search_ccd as b

RATES = (-18, -6, 6, 18)


def schedule():
    sites = b.grid7_injections(45, 1)
    rates = {(x, y): RATES[(k // 64 + k % 4) % 4] for k, (x, y, _, _) in enumerate(sites)}
    if len(sites) != 256 or len(rates) != 256:
        raise ValueError("expected 256 distinct sites")
    return rates


@contextmanager
def field_settings(field):
    """Scope the existing command-line settings to a single sequential driver."""
    if field not in ("14", "32"):
        raise ValueError("unrecognized field")
    saved = b.CAMERA, b.CCD, b.GRID7_FACTORS
    try:
        b.set_camera(field[0])
        b.set_ccd(field[1])
        b.GRID7_FACTORS = boxes.FAINT
        yield
    finally:
        b.CAMERA, b.CCD, b.GRID7_FACTORS = saved


def run(field: str, root: Path, out: Path):
    with field_settings(field):
        _run(field, root, out)


def _run(field, root, out):
    rates = schedule()
    src = root / "stage2"
    out.mkdir()
    zero = out / "zero"
    zero.mkdir()

    def prepare(i, j, motion):
        return b.prepare_core(root / "binned", src, "grid7", i, j, "stage3", "V4b5", True, grid7_rates=motion)

    def score(prep, folder, i, j):
        b.score_unit(prep, folder, ["grid7"], i, j, "stage3", "V4b5")
        print(field, folder.name, i, j, len(prep.trials), flush=True)

    score(prepare(0, 0, dict.fromkeys(rates, 0)), zero, 0, 0)
    for name in ("core-0-0.tsv", "shells-core-0-0.tsv"):
        rel = Path("search3-V4b5-grid7") / name
        if (zero / rel).read_bytes() != (src / rel).read_bytes():
            raise ValueError(f"changed zero-rate replay {name}")
    with ThreadPoolExecutor(max_workers=1) as pool:
        work = pool.submit(prepare, 0, 0, rates)
        for c in range(64):
            prep = work.result()
            if c < 63:
                work = pool.submit(prepare, (c + 1) % 8, (c + 1) // 8, rates)
            score(prep, out, c % 8, c // 8)
            del prep


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("field", choices=("14", "32"))
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.field, args.root, args.out)
