"""Reuse verified, ordered matched-filter measurements between covariance experiments."""

import argparse
import hashlib
import json
from pathlib import Path

import gls
import numpy as np

HERE = Path(__file__).resolve().parent
SHAPE = (718, 2, 289)
SIZE = 8 * int(np.prod(SHAPE))


def bind(payload, record):
    if len(payload) != SIZE:
        raise ValueError("wrong cache length")
    return dict(
        data_sha256=hashlib.sha256(payload).hexdigest(),
        control_sha256=hashlib.sha256(record).hexdigest(),
        dtype="<f8",
        shape=list(SHAPE),
    )


def samples(payload, record, expected):
    if bind(payload, record) != expected:
        raise ValueError("changed cache or control registration")
    a = np.frombuffer(payload, dtype="<f8").reshape(SHAPE)
    i = 0
    for row in json.loads(record)["rows"]:
        n = row["images"]
        if n < 1 or len(row["reference_candidates"]) != n or i + n > len(a):
            raise ValueError("invalid exposure group")
        yield a[i : i + n], row["reference_candidates"], gls.EAST
        i += n
    if i != len(a):
        raise ValueError("incomplete cache consumption")


def read_cache(path):
    with path.open("rb") as stream:
        payload = stream.read(SIZE + 1)
    record = (HERE / "control-transfer.json").read_bytes()
    return samples(payload, record, json.loads((HERE / "score-cache.json").read_text()))


def generate(data, path):
    import control_transfer as c

    if not np.array_equal(gls.EAST, c.h.X - c.h.HALF):
        raise ValueError("changed sky grid")
    record = (HERE / "control-transfer.json").read_bytes()
    maps = []
    measured = c.build(data, collect=maps)
    if measured != json.loads(record):
        raise ValueError("raw variance replay differs")
    payload = np.concatenate(maps).astype("<f8").tobytes()
    expected = json.loads((HERE / "score-cache.json").read_text())
    if bind(payload, record) != expected:
        raise ValueError("unexpected pixel record")
    with path.open("xb") as stream:
        stream.write(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--from-images", type=Path)
    args = parser.parse_args()
    if args.from_images:
        generate(args.from_images, args.cache)
    result = gls.build(read_cache(args.cache))
    if json.dumps(result, indent=1, allow_nan=False) + "\n" != (HERE / "gls.json").read_text():
        raise SystemExit("GLS replay differs")
