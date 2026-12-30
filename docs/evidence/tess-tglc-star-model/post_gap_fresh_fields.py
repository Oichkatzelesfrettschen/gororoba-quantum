"""The after-gap offset bias on fields of TESS sector 59 that no run has read.

The predictions are those of PREDICTIONS-post-gap-fresh-fields.md. A field is the path of 2010 WD81 in sector 59
(camera 1, CCD 4) moved by a whole number of detector columns and rows, so it holds no body: the offset bias needs
none. Each subcommand names a field by its place K in FIELDS, counted from 1, and works in OUT/fKK.

  place TNO2 OUT K     the moved ephemeris, the probe cutout and the plan of the square; reads headers and no flux
  fetch OUT K          the four TESScut tiles of the square
  cone OUT K           the Gaia DR3 cone about the square's center
  gls OUT K            gls_forced_recovery.py tno2 at 5.0 day lags -> OUT/fKK/59/gls.npz and gls.tsv, under the
                       settings of this commit (those of the retained gls-gap tables)
  screen TSV [--out JSON | --check JSON]
                       the offset median of a track table against SCREEN; reads no bin
  share NPZ [--out JSON | --check JSON]
                       the share of the offset median that the bins after each gap hold
  --self-test

TNO2 is the folder of tno2_forced_recovery.py, whose sector 59 headers and ephemeris fix the motion.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import bin_order  # noqa: E402
import strap_distance as sd  # noqa: E402

SECTOR = 59
# (columns, rows) by which the path moves. The first field keeps the columns of the read square; the others put the
# track at the same 5.15 columns below the first column of another listed M2 group.
FIELDS = (
    (0, -160),
    (-128, -320),
    (222, -160),
    (-256, -160),
    (350, -320),
    (-384, -320),
    (478, -160),
    (-512, -160),
    (606, -320),
    (-640, -320),
    (734, -160),
    (-768, -160),
    (862, -320),
    (0, -480),
)
# One-based FFI rows 1492 to 1739 of this CCD are a strip that the cross-sector search read.
READ_ROWS = (1492, 1739)
READ_SQUARE = (943, 1362)
SCREEN = 3.0
BAND = (0.8, 1.2)
TOLERANCE = 0.2
ROUNDS = 4


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def folder(out: Path, k: int) -> Path:
    require(1 <= k <= len(FIELDS), f"field {k} is not listed")
    return out / f"f{k:02d}"


def fresh(square: list[int]) -> bool:
    """The 140 pixel square at this one-based FFI corner misses the read square and the read strip."""
    left, bottom = square
    size = 140
    beside = abs(left - READ_SQUARE[0]) >= size or abs(bottom - READ_SQUARE[1]) >= size
    return beside and (bottom + size - 1 < READ_ROWS[0] or bottom > READ_ROWS[1])


def moved_table(body: str, sky: np.ndarray) -> str:
    """A Horizons observer table with the right ascension and declination of its rows replaced."""
    record = json.loads(body)
    head, rest = record["result"].split("$$SOE")
    rows, tail = rest.split("$$EOE")
    lines = rows.strip().splitlines()
    require(len(lines) == len(sky), "the table and the positions differ in length")
    out = []
    for line, (ra, dec) in zip(lines, sky, strict=True):
        cells = line.split(",")
        cells[3], cells[4] = f" {ra:.9f}", f" {dec:.9f}"
        out.append(",".join(cells))
    record["result"] = head + "$$SOE\n" + "\n".join(out) + "\n$$EOE" + tail
    return json.dumps(record)


def gap_time() -> float:
    """Time of the first bin after the orbit gap in the retained table of 2010 WD81, sector 59."""
    _, time = bin_order.shares("tno2-59-gls")
    parts = bin_order.segments(time)
    require(len(parts) == 2, "the retained table has other than one gap")
    return float(time[parts[1][0]])


def detector(wcs, corner, times, pos, t):
    """One-based FFI (column, row) of the path at time t, through a cutout's WCS and its one-based corner."""
    sky = np.array([[np.interp(t, times, c) for c in pos.T]])
    return wcs.all_world2pix(sky, 0)[0] + np.asarray(corner, float)


def place(tno2: Path, out: Path, k: int) -> dict:
    import tno2_forced_recovery as tf

    target = folder(out, k) / str(SECTOR)
    require(not (target / "tile0.zip").exists(), f"{target} holds tiles; its place is fixed")
    target.mkdir(parents=True, exist_ok=True)
    corner, ccd, wcs, times, pos = sd.frame("tno2", SECTOR, tno2, None)
    require(ccd == tf.SECTORS[SECTOR][0], "the read square lies on another CCD")
    t = gap_time()
    # frame() returns the WCS of the square, whose zero-based pixel p sits at one-based corner + p.
    start = detector(wcs, corner, times, pos, t)
    aim = start + np.asarray(FIELDS[k - 1], float)
    body = (tno2 / str(SECTOR) / "ephem.json").read_text()
    shift = np.asarray(FIELDS[k - 1], float)
    tf.SECTORS = {SECTOR: tf.SECTORS[SECTOR]}
    for number in range(ROUNDS):
        sky = wcs.all_pix2world(wcs.all_world2pix(pos, 0) + shift, 0)
        (target / "ephem.json").write_text(moved_table(body, sky))
        tf.plan(folder(out, k))
        _, probe_corner, probe_wcs = tf.ccd_member(target / "probe.zip", SECTOR, ccd)
        moved_times, moved = tf.ephemeris(target / "ephem.json")
        got = detector(probe_wcs, probe_corner, moved_times, moved, t)
        miss = got - aim
        if np.abs(miss).max() <= TOLERANCE:
            break
        shift = shift - miss
        # The next round reads a probe at the corrected midpoint, where its local WCS holds.
        (target / "probe.zip").rename(target / f"probe-round{number}.zip")
    else:
        raise ValueError(f"field {k} lies {miss} from its place after {ROUNDS} rounds")
    plan = json.loads((target / "plan.json").read_text())
    require(plan["science"], f"the square of field {k} leaves the science pixels")
    require(fresh(plan["square"]), f"the square of field {k} holds pixels that a run has read")
    column = sd.science_column(0, got[0])
    distance, strap = sd.strap_distance(column)
    aimed = sd.strap_distance(sd.science_column(0, aim[0]))
    require(strap == aimed[1] and abs(distance - aimed[0]) <= TOLERANCE, f"field {k} lies beside another column")
    require(sd.STRAPS[strap] == "M2" and column < strap, f"field {k} does not lie below a listed M2 group")
    record = {
        "field": k,
        "moved_by": list(FIELDS[k - 1]),
        "square": plan["square"],
        "time_after_gap": sd.rounded(t, 6),
        "science_column_after_gap": sd.rounded(column, 5),
        "row_after_gap": sd.rounded(float(got[1]), 5),
        "miss": [sd.rounded(float(v), 5) for v in miss],
        "strap_distance": sd.rounded(distance),
        "nearest_strap": int(strap),
        "nearest_layer": sd.STRAPS[strap],
    }
    (folder(out, k) / "placement.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    return record


def fetch(out: Path, k: int, cone: bool) -> None:
    import tno2_forced_recovery as tf

    tf.SECTORS = {SECTOR: tf.SECTORS[SECTOR]}
    (tf.cone if cone else tf.fetch)(folder(out, k), [SECTOR])


def gls(out: Path, k: int) -> None:
    import gls_forced_recovery as gfr

    gfr.tno2(folder(out, k), SECTOR, gfr.T_MAX, "gls")


def screen(table: str) -> dict:
    """Median S/N of the 84 offset tracks of a track table, against SCREEN."""
    head, *lines = table.strip().splitlines()
    names = head.split("\t")
    rows = [dict(zip(names, line.split("\t"), strict=True)) for line in lines]
    offsets = [r for r in rows if r["track"] == "forward" and float(r["offset"]) != 0]
    require(len(rows) == 86 and len(offsets) == 84, "the table holds other than 84 offset tracks")
    values = np.array([float(r["snr"]) for r in offsets])
    require(bool(np.isfinite(values).all()), "an offset track has no score")
    median = float(np.median(values))
    return {
        "offset_median": sd.rounded(median),
        "offset_scatter": sd.rounded(1.4826 * float(np.median(np.abs(values - median)))),
        "screen": SCREEN,
        "passes": bool(abs(median) >= SCREEN),
    }


def share(amplitude: np.ndarray, variance: np.ndarray, time: np.ndarray) -> dict:
    """Share of the offset median held by the WIDTH bins after each gap: one less the median without them over it."""
    part, kept = bin_order.shares_of(amplitude, variance, time, "field")
    full = bin_order.filled(part)[bin_order.OFFSETS]
    after = [lo for lo, _ in bin_order.segments(kept)[1:]]
    require(bool(after), "the table has no gap")
    keep = np.ones(len(kept), bool)
    for gap in after:
        keep[gap : gap + bin_order.WIDTH] = False
    whole = float(np.median(full.sum(axis=1)))
    without = float(np.median(full[:, keep].sum(axis=1)))
    require(abs(whole) >= SCREEN, "the field does not pass the screen; its share is not scored")
    value = 1 - without / whole
    return {
        "bins": len(kept),
        "gaps": len(after),
        "bins_after_gaps": int((~keep).sum()),
        "offset_median": sd.rounded(whole),
        "offset_median_without": sd.rounded(without),
        "share": sd.rounded(value),
        "band": list(BAND),
        "FF-2": "holds" if BAND[0] <= value <= BAND[1] else "fails",
        "windows": bin_order.windows(part, kept),
    }


def self_test() -> None:
    def refused(build, message):
        try:
            build()
        except ValueError:
            return
        raise ValueError(message)

    require(len(FIELDS) == 14 and len(set(FIELDS)) == 14, "the list holds other than 14 distinct fields")
    # After the gap the read track lies at science column 967.85; each move puts it 5.15 below a listed M2 group.
    for columns, _ in FIELDS:
        distance, strap = sd.strap_distance(967.853 + columns)
        require(abs(distance - 5.147) < 1e-9 and sd.STRAPS[strap] == "M2", f"a move of {columns} misses its group")
    # No two squares of 140 pixels overlap, and none overlaps the read square at (0, 0).
    places = [(0, 0), *FIELDS]
    for i, a in enumerate(places):
        for b in places[i + 1 :]:
            require(abs(a[0] - b[0]) >= 140 or abs(a[1] - b[1]) >= 140, f"the squares at {a} and {b} overlap")

    rows = " 2022-Nov-25 00:00, , , 10.5, -3.25,\n 2022-Nov-25 01:00, , , 10.6, -3.26,\n"
    for columns, lines in FIELDS:
        square = [READ_SQUARE[0] + columns, READ_SQUARE[1] + lines]
        require(fresh(square) and fresh([square[0] + 3, square[1] + 3]), f"the square at {square} holds read pixels")
    require(not fresh([943, 1362]) and not fresh([943 + 139, 1362 - 139]), "the read square counts as fresh")
    require(not fresh([300, 1353]) and fresh([300, 1352]) and not fresh([300, 1739]), "the read strip counts as fresh")
    require(fresh([300, 1740]), "a square above the read strip counts as read")
    require(fresh([943 + 140, 1352]) and not fresh([943 + 139, 1352]), "a square beside the read square is misjudged")
    require(fresh([943, 1362 - 140]) and not fresh([943, 1362 - 139]), "a square below the read square is misjudged")
    body = json.dumps({"result": "head\n$$SOE\n" + rows + "$$EOE\ntail"})
    moved = json.loads(moved_table(body, np.array([[11.123456789, 2.0], [12.0, -3.987654321]])))["result"]
    require(moved.startswith("head\n$$SOE\n") and moved.endswith("$$EOE\ntail"), "the table loses its frame")
    kept = [r.split(",") for r in moved.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]
    require([r[0].strip() for r in kept] == ["2022-Nov-25 00:00", "2022-Nov-25 01:00"], "the times change")
    got = [[float(r[3]), float(r[4])] for r in kept]
    require(got == [[11.123456789, 2.0], [12.0, -3.987654321]], "the positions are not replaced to nine decimals")
    refused(lambda: moved_table(body, np.zeros((3, 2))), "a table of another length was written")

    def table(values):
        lines = [
            "track\toffset\tamplitude\tstandard_error\tsnr\tbins\twalsh_snr_high",
            "forward\t0.0\t1\t1\t50.0\t9\t0",
        ]
        lines += [f"forward\t{8 + k}\t1\t1\t{v}\t9\t0" for k, v in enumerate(values)]
        return "\n".join([*lines, "reverse\t0.0\t1\t1\t-70.0\t9\t0"]) + "\n"

    require(screen(table([-3.0] * 84))["passes"], "a median of -3 does not pass")
    require(not screen(table([2.99] * 84))["passes"], "a median of 2.99 passes")
    require(screen(table([3.0] * 84))["passes"] and not screen(table([-2.99] * 84))["passes"], "the screen has a sign")
    scatter = screen(table([0.0] * 42 + [2.0] * 42))["offset_scatter"]
    require(abs(scatter - 1.4826) < 1e-3, "the scatter is not 1.4826 MAD")
    require(screen(table([3.0] * 43 + [90.0] * 41))["offset_median"] == 3.0, "the statistic is not the median")
    # The forward and the reverse track stay out: 84 quiet offsets beside a forward score of 50 do not pass.
    require(screen(table([0.0] * 84))["offset_median"] == 0.0, "the forward or the reverse track enters the median")
    refused(lambda: screen(table([1.0] * 83)), "a table of 83 offset tracks was scored")
    refused(lambda: screen(table([float("nan")] + [1.0] * 83)), "a track without a score was scored")

    # Two segments of 30 bins, unit variance: a track's S/N is the sum of its amplitudes over the root of 60.
    time = np.concatenate([np.arange(30) * 0.125, 6.0 + np.arange(30) * 0.125])
    root = np.sqrt(60.0)

    def arrays(after, elsewhere):
        amplitude = np.zeros((86, 60))
        amplitude[bin_order.OFFSETS, 30:40] = after * root / 10
        amplitude[bin_order.OFFSETS, :30] += elsewhere * root / 50
        amplitude[bin_order.OFFSETS, 40:] += elsewhere * root / 50
        return amplitude, np.ones((86, 60)), time

    whole = share(*arrays(-10.0, 0.0))
    require(
        whole["share"] == 1.0 and whole["FF-2"] == "holds" and whole["offset_median"] == -10.0, "a bias after the gap"
    )
    require(whole["bins_after_gaps"] == 10 and whole["gaps"] == 1, "the window is not the ten bins after the gap")
    spread = share(*arrays(-2.0, -8.0))
    require(spread["share"] == 0.2 and spread["FF-2"] == "fails", "a bias spread over the sector holds")
    for after, elsewhere, verdict in ((-7.95, -2.05, "fails"), (-8.05, -1.95, "holds"), (-12.05, 2.05, "fails")):
        scored = share(*arrays(after, elsewhere))
        require(scored["FF-2"] == verdict, f"a share of {scored['share']} is not {verdict}")
    refused(lambda: share(*arrays(-2.0, 0.0)), "a field under the screen was scored")
    other = share(*arrays(10.0, 0.0))
    require(other["share"] == 1.0 and other["offset_median"] == 10.0, "a positive bias is not scored")
    # Three segments: the ten bins after each of the two gaps leave the median.
    long = np.concatenate([time, 12.0 + np.arange(30) * 0.125])
    twice = np.zeros((86, 90))
    twice[bin_order.OFFSETS, 30:40] = twice[bin_order.OFFSETS, 60:70] = -5.0 * np.sqrt(90.0) / 10
    both = share(twice, np.ones((86, 90)), long)
    require(both["gaps"] == 2 and both["bins_after_gaps"] == 20 and both["share"] == 1.0, "the second gap stays in")
    refused(lambda: share(twice[:, :30] - 1.0, np.ones((86, 30)), long[:30]), "a table without a gap was scored")
    wild = arrays(-10.0, 0.0)
    wild[0][5, :30] = 1e4
    require(share(*wild)["offset_median"] == -10.0, "one track moves the offset median")
    late = arrays(0.0, 0.0)
    late[0][bin_order.OFFSETS, 31:41] = -10.0 * root / 10
    require(share(*late)["share"] == 0.9, "the window starts elsewhere than the first bin after the gap")
    print("self-test passed")


def emit(record: dict, args: list[str]) -> None:
    text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    if not args:
        print(text, end="")
    elif args[0] == "--out":
        require(not Path(args[1]).exists(), f"{args[1]} exists")
        Path(args[1]).write_text(text)
        print(text, end="")
    else:
        require(Path(args[1]).read_text() == text, f"{args[1]} differs from its input")
        print(f"{Path(args[1]).name} reproduced")


def main() -> None:
    command, *args = sys.argv[1:] or [""]
    tail = args[1:]
    checked = not tail or (len(tail) == 2 and tail[0] in ("--out", "--check"))
    if command == "--self-test" and not args:
        self_test()
    elif command == "place" and len(args) == 3:
        print(json.dumps(place(Path(args[0]).resolve(), Path(args[1]).resolve(), int(args[2])), sort_keys=True))
    elif command in ("fetch", "cone") and len(args) == 2:
        fetch(Path(args[0]).resolve(), int(args[1]), command == "cone")
    elif command == "gls" and len(args) == 2:
        gls(Path(args[0]).resolve(), int(args[1]))
    elif command == "screen" and args and checked:
        emit(screen(Path(args[0]).read_text()), tail)
    elif command == "share" and args and checked:
        with np.load(args[0]) as data:
            emit(share(data["amplitudes"], data["variances"], data["time"]), tail)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
