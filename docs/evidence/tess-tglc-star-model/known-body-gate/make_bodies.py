"""Write bodies.tsv, the body list of the known-body gate, from the retained tables.

  make_bodies.py [--check]

A CCD holds its catalogued bodies of in-grid-forced-scores (fixed exclusion) and the bodies brighter than V 22 on
science pixels below the 30 au floor of the trial grid that the forced scores lack. A body is usable when the larger
of the two JPL Horizons 3-sigma errors of uncertainty.tsv (geocentric, 2019-12-11 12:00 UT) is under 5 arcsec, else
lost. A body without a JPL estimate takes the MPC value of mpc-uncertainty.tsv (mpc_uncertainty.py) under the same
limit. A body without either estimate belongs to neither group: the list leaves it out and names it.
Bodies that JPL did not list when the census was read stand in added-bodies.tsv, with their JPL Horizons elements and
place at that time and a bound on their error; they end the list.
--check compares with the retained bodies.tsv and writes nothing."""

from __future__ import annotations

import argparse
import csv
import sys
from collections.abc import Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
CENSUS = {3: "blind-s19-ccd3/known-bodies.tsv", 4: "blind-s19-ccd/known-bodies.tsv"}
FLOOR_AU, BRIGHT_V, USABLE_ARCSEC = 30.0, 22.0, 5.0


def read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def select(
    forced: list[dict[str, str]],
    censuses: Mapping[int, Mapping[str, dict[str, str]]],
    errors: Mapping[str, tuple[str, str]],
    second: Mapping[str, float] | None = None,
) -> tuple[str, list[str]]:
    """The text of bodies.tsv and the bodies left out for lack of an error estimate. second holds the 3-sigma errors
    of another source, read only for a body that JPL gives no estimate."""
    lines = ["name\tclass\tV\tdelta_au\tcolumn\trow\tsigma3_arcsec\tccd"]
    left_out: list[str] = []
    seen: set[str] = set()
    for ccd, census in censuses.items():
        names = [r["name"] for r in forced if r["ccd"] == str(ccd)]
        names += [
            name
            for name, r in census.items()
            if name not in names
            and r["on_science_pixels"] == "true"
            and float(r["V"]) < BRIGHT_V
            and float(r["delta_au"]) < FLOOR_AU
        ]
        for name in names:
            if name in seen:
                raise ValueError(f"{name} stands on two CCDs")
            seen.add(name)
            if "n.a." not in errors[name]:
                sigma = max(float(v) for v in errors[name])
            elif second and name in second:
                sigma = second[name]
            else:
                left_out.append(name)
                continue
            r = census[name]
            kind = "usable" if sigma < USABLE_ARCSEC else "lost"
            delta = f"{float(r['delta_au']):.3f}"
            lines.append("\t".join([name, kind, r["V"], delta, r["column"], r["row"], f"{sigma:.3g}", str(ccd)]))
    return "\n".join(lines) + "\n", left_out


def body_table() -> tuple[str, list[str]]:
    """select over the retained tables."""
    errors = {r["name"]: (r["ra_3s"], r["dec_3s"]) for r in read(HERE / "uncertainty.tsv")}
    forced = read(EVIDENCE / "in-grid-forced-scores/fixed-exclusion/forced-scores.tsv")
    censuses = {ccd: {r["name"]: r for r in read(EVIDENCE / table)} for ccd, table in CENSUS.items()}
    second = {r["name"]: float(r["sigma3_arcsec"]) for r in read(HERE / "mpc-uncertainty.tsv")}
    text, left_out = select(forced, censuses, errors, second)
    for r in read(HERE / "added-bodies.tsv"):
        kind = "usable" if float(r["sigma3_arcsec"]) < USABLE_ARCSEC else "lost"
        cells = (r["name"], kind, r["V"], r["delta_au"], r["column"], r["row"], r["sigma3_arcsec"], r["ccd"])
        text += "\t".join(cells) + "\n"
    return text, left_out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text, left_out = body_table()
    path = HERE / "bodies.tsv"
    if left_out:
        print("left out, no error estimate:", "; ".join(left_out))
    if args.check:
        same = path.read_text() == text
        print("bodies.tsv matches" if same else "bodies.tsv differs from the retained tables")
        return 0 if same else 1
    path.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
