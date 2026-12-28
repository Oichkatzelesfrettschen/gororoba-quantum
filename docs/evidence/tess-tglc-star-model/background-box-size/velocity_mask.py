"""Compare paired sector 20 trials on the registered ring and the clear sites."""

import csv
from pathlib import Path


def read(path):
    with path.open() as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    result = {int(row["member"]): row for row in rows}
    if len(rows) != 16 or len(result) != 16:
        raise ValueError("expected 16 distinct injected members")
    return result


def outcomes(path, places, clear, *, blank=False):
    rows = read(path)
    if rows.keys() != places.keys():
        raise ValueError("changed members")
    prefix = "" if clear else "registered_"
    hits = set()
    reverse = 0
    for member, row in rows.items():
        if any(row[k] != places[member][prefix + k] for k in ("dx", "dy")):
            raise ValueError("unpaired coordinates")
        p = float(row["p"])
        if blank:
            other = float(row["p_reverse"])
            if not 0 < other <= 1:
                raise ValueError("invalid reverse rank")
            reverse += other <= 0.01
        if not 0 < p <= 1 or row["recovered"] != str(int(p <= 0.01)):
            raise ValueError("invalid place rank")
        if p <= 0.01:
            hits.add(member)
    if blank and max(len(hits), reverse) > 2:
        raise ValueError("too many blank alarms")
    return hits


def paired(root):
    raw = root / "20-3-4"
    masked = root / "20-3-4-masked"
    places = read(masked / "clear-places.tsv")
    if any(row["clear"] != "1" for row in places.values()):
        raise ValueError("incomplete clear placements")
    for flux in ("0", "0.26", "0.4", "0.5"):
        ring = f"injections1-{flux}.tsv"
        clear = f"injections1-clear-places-{flux}.tsv"
        a = outcomes(raw / ring, places, False, blank=flux == "0")
        b = outcomes(masked / ring, places, False, blank=flux == "0")
        c = outcomes(raw / clear, places, True, blank=flux == "0")
        d = outcomes(masked / clear, places, True, blank=flux == "0")
        for name, left, right in (("mask_ring", a, b), ("mask_clear", c, d), ("move_raw", a, c), ("move_masked", b, d)):
            yield flux, name, len(left), len(right), len(right - left), len(left - right)


if __name__ == "__main__":
    print("flux comparison before after gains losses")
    for record in paired(Path(__file__).resolve().parents[1] / "blind-s19-cam3-ccd2" / "cross-sector"):
        print(*record)
