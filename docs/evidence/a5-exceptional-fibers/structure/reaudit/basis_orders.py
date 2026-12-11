"""Compare sorted bases, paired slimgb wall times and positive grading obstructions."""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import slimgb_degbound as original

sys.path.insert(0, str(original.ROOT / "gororoba_quantum"))
import parallel  # noqa: E402


def basis(n: int, engine: str, bound: int, reduced: bool) -> tuple[str, int]:
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / "basis"
        program = (
            'LIB "general.lib";\n'
            + original.INPUT.read_text()
            + (
                f"\noption({'redSB' if reduced else 'noredSB'});ideal K=J+maxideal({n});"
                f"degBound={bound};ideal B={engine}(K);"
                f'write(":w {output}",string(sort(B)[1]));quit;\n'
            )
        )
        start = time.monotonic_ns()
        result = subprocess.run(
            ["Singular", "-q", "--no-rc"], input=program, text=True, capture_output=True, check=True, timeout=180
        )
        elapsed = time.monotonic_ns() - start
        if result.stderr or "?" in result.stdout or not output.stat().st_size:
            raise ValueError(result.stderr + result.stdout)
        return hashlib.sha256(output.read_bytes()).hexdigest(), elapsed


def obstruction(name: str) -> list[str]:
    import re

    text = (original.INPUT.parent / name).read_text().split("ideal J=", 1)[1].split(";", 1)[0]
    for index, poly in enumerate(text.split(","), 1):
        terms = [t for t in re.split("[+-]", poly) if t.strip()]
        for small in terms:
            for large in terms:
                if large.startswith(small + "*") and re.fullmatch(r"t[0-9]+", large[len(small) + 1 :]):
                    return [str(index), small, large]
    raise ValueError(name)


def check_obstructions(data: dict[str, Any]) -> None:
    """Read the combined nonzero terms of each polynomial in the residue field."""
    for name in ("xm-nm", "e8-nm"):
        index, small, large = data["weights"][name]
        program = (original.INPUT.parent / (name + ".sing")).read_text()
        program += (
            f"\npoly z=J[{index}];for(int j=1;j<=size(z);j++){{"
            f"if(leadmonom(z[j])=={small}||leadmonom(z[j])=={large}){{print(leadmonom(z[j]));}}}};quit;\n"
        )
        result = subprocess.run(
            ["Singular", "-q", "--no-rc"], input=program, text=True, capture_output=True, check=True, timeout=10
        )
        if result.stderr or sorted(result.stdout.splitlines()) != sorted([large, small]):
            raise ValueError("missing nonzero term")


def build() -> dict[str, Any]:
    data: dict[str, Any] = {"weights": {k: obstruction(k + ".sing") for k in ("xm-nm", "e8-nm")}}
    if basis(6, "slimgb", 0, False)[0] == basis(6, "slimgb", 1, False)[0]:
        raise ValueError("negative control")
    for n in range(9, 14):
        std = basis(n, "std", 0, True)[0]
        interred = basis(n, "interred", 0, True)[0]
        row: dict[str, Any] = {"std": std, "interred": interred}
        for reduced in (True, False):
            runs = []
            for bound in (0, n, n, 0):
                digest, ns = basis(n, "slimgb", bound, reduced)
                runs.append({"bound": bound, "digest": digest, "ns": ns})
            row["redSB" if reduced else "noredSB"] = runs
        print(n, std == interred, flush=True)
        data[str(n)] = row
    return data


def validate(data: dict[str, Any]) -> None:
    records = Path(__file__).with_name("slimgb-degbound-digests.jsonl")
    baseline = {row["N"]: row["sha256_unbounded"] for row in map(json.loads, records.read_text().splitlines())}
    if set(data) != {"weights", *(str(n) for n in range(9, 14))}:
        raise ValueError("degree coverage")
    if data["weights"] != {k: obstruction(k + ".sing") for k in ("xm-nm", "e8-nm")}:
        raise ValueError("weight obstruction")
    for n in range(9, 14):
        row = data[str(n)]
        if row["std"] != row["interred"] or row["std"] != baseline[n]:
            raise ValueError("standard basis")
        for mode in ("redSB", "noredSB"):
            runs = row[mode]
            if [run["bound"] for run in runs] != [0, n, n, 0]:
                raise ValueError("pair order")
            if mode == "noredSB" and runs[0]["digest"] == runs[1]["digest"]:
                raise ValueError("missing unreduced difference")
            for index, run in enumerate(runs):
                if type(run["ns"]) is not int or run["ns"] <= 0:
                    raise ValueError("elapsed time")
                if run["digest"] != runs[3 - index]["digest"] or len(bytes.fromhex(run["digest"])) != 32:
                    raise ValueError("repeat digest")
                if mode == "redSB" and run["digest"] != baseline[n]:
                    raise ValueError("reduced digest")


def replay(case: tuple[int, str]) -> str:
    n, engine = case
    return basis(n, engine, 0, True)[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--check", type=Path)
    group.add_argument("--self-test", type=Path)
    args = parser.parse_args()
    if args.out:
        data = build()
        validate(data)
        args.out.write_text(json.dumps(data, sort_keys=True, indent=1) + "\n")
        return
    data = json.loads((args.check or args.self_test).read_text())
    validate(data)
    if args.self_test:
        for item, key in ((data, "weights"), (data["9"], "std"), (data["9"], "interred")):
            original_value, item[key] = item[key], None
            try:
                validate(data)
            except ValueError:
                item[key] = original_value
                continue
            raise ValueError("accepted altered witness")
        runs = data["9"]["noredSB"]
        saved_digest = runs[1]["digest"]
        runs[1]["digest"] = runs[2]["digest"] = runs[0]["digest"]
        try:
            validate(data)
        except ValueError:
            runs[1]["digest"] = runs[2]["digest"] = saved_digest
        else:
            raise ValueError("accepted duplicated unreduced basis")
        for key, bad in (("bound", 1), ("ns", 0), ("digest", "00" * 32)):
            run = data["9"]["redSB"][0]
            saved, run[key] = run[key], bad
            try:
                validate(data)
            except ValueError:
                run[key] = saved
                continue
            raise ValueError("accepted corrupt run")
        return
    check_obstructions(data)
    if basis(6, "slimgb", 0, False)[0] == basis(6, "slimgb", 1, False)[0]:
        raise ValueError("negative control")
    cases = [(n, engine) for n in range(9, 14) for engine in ("std", "interred")]
    digests = parallel.ordered_map(replay, cases, min_items=1)
    for (n, engine), digest in zip(cases, digests, strict=True):
        if digest != data[str(n)][engine]:
            raise ValueError(f"basis replay: N={n}, engine={engine}")


if __name__ == "__main__":
    main()
