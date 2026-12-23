"""Compare the forward and the reversed trial bank of the joint fit: size, norms and direction of motion.

Usage: python compare_banks.py BINNED STAGE2 OUT I,J [I,J ...]

A track s on the images scores s'Gu / sqrt(s'Gs). The reversed track on the reversed images with the reversed G
gives the same number, so the two passes can differ only through their banks and the data. Here the reversed bank is
read along the time of the data. OUT holds, per core and pass, the number of tracks, the 10th, 50th and 90th percentile
of the norm, the mean displacement from the first to the last bin in columns and rows, and the tracks that both banks
share.
"""

import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_fit  # noqa: E402


def shared(a, b):
    """Number of tracks of a that b holds too."""
    known = {track.tobytes() for track in b}
    return sum(track.tobytes() in known for track in a)


def core_rows(name, binned, stage2):
    """The two table rows of core I,J."""
    import blind_search_ccd as ccd
    from track_scale import geometry

    from tess.blind_search import centre_kernel

    i, j = map(int, name.split(","))
    geo = geometry(binned, stage2, i, j)
    cube, _ = ccd._core_cube(Path(binned), Path(stage2), i, j)
    grid = np.load(Path(stage2) / "grids.npy")[geo["tile"]]
    y0, y1, x0, x1 = geo["window"]
    _, _, covariance = joint_fit.joint_images(cube, centre_kernel(grid), (slice(y0, y1), slice(x0, x1)))
    g, rho = joint_fit.precision(covariance), joint_fit.autocorrelation(grid)
    forward = joint_fit.trial_bank(geo, stage2, geo["times"])
    backward = joint_fit.trial_bank(geo, stage2, joint_fit.mirrored(geo["times"], geo["t0"]))[:, ::-1].copy()
    rows = []
    for label, bank in (("forward", forward), ("reverse", backward)):
        norm = np.percentile(joint_fit.bank_norms(g, rho, bank), [10, 50, 90])
        move = (bank[:, -1] - bank[:, 0]).mean(0)
        rows.append(
            f"{name}\t{label}\t{len(bank)}\t"
            + "\t".join(f"{v:.2f}" for v in norm)
            + f"\t{move[0]:.1f}\t{move[1]:.1f}\t{shared(forward, backward)}"
        )
    return rows


def main():
    from parallel import ordered_map

    binned, stage2, out, *names = sys.argv[1:]
    lines = ["core\tpass\ttracks\tnorm_10\tnorm_50\tnorm_90\tcolumns\trows\tshared"]
    for rows in ordered_map(partial(core_rows, binned=binned, stage2=stage2), names, min_items=2):
        lines += rows
    Path(out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
