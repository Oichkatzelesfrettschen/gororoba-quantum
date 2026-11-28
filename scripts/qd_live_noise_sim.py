"""Live-figure noisy simulation of retained Belenos runs on Perceval's SLOS backend.

The module answers one question: can Perceval's source and detector imperfections,
set to a platform record's published figures, produce the routing collapse of
qd_belenos_cone (an iteration whose one-click mass leaves the served mesh's light
cone while an iteration of the same mesh stays inside it)? A figure-driven
simulation is a function of the served circuit, its input and the figures, so
two entries that share a mesh and an input receive one prediction; the retained
entries of one mesh that differ in outcome decide the question.

Per retained entry the simulation builds the Perceval Circuit of the served computed_circuit from the
couplers and numeric phases that qd_belenos_mesh.decode reads (qd_native_circuit refuses a symbolic expression,
which Perceval's deserializer would sympy-evaluate), reads the occupation of computed_input as text, runs
Processor("SLOS") with single-click detectors (Detector.ppnr(1, 1, efficiency)) and reads the exact output
distribution, so no random generator runs and no seed enters. Only static source, detector and dark-count
imperfections enter; Perceval's NoiseModel(phase_error=...) is not simulated, so phase noise stays an open
mechanism of the collapse.
The arms add one imperfection group each:

- ideal: no noise, the served unitary alone;
- noise: perceval.NoiseModel(indistinguishability = HOM, g2, transmittance);
- noise_eff: noise plus a per-mode detector wire efficiency t_out / max t_out
  (the receipt's t_out is a relative sensitivity weight, so the efficiencies
  are a relative-weight reading);
- noise_dark: noise plus the receipt's dark counts as independent clicks per
  clock pulse, rate / (clock x 1e6), over pulses = samples / physical_perf of the served entry (the pulses the
  chip clocked for the observed samples, so the arm compares with the observed run, not with the figure-driven
  prediction);
- noise_eff_dark: both.

Dark clicks add to the expected one-click counts to first order (a dark click
that coincides with a signal click would read as a two-click sample). Each arm
runs with the served input and with the reference input, the block's source
mode, which removes a per-iteration input_mode switch. Expected counts feed
qd_belenos_cone.cell, so in_block_cone and tvd_cone_from_ideal read exactly as
in the retained reading.

Usage: "$PYTHON" scripts/qd_live_noise_sim.py (--write OUT RUN... | --check OUT RUN... | --self-test)
         [--perfs PATH | --newest-catalogue RUNS_DIR]
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))

import qd_belenos_cone as cone_lib  # noqa: E402
import qd_belenos_mesh as mesh_lib  # noqa: E402
import qd_native_circuit as native  # noqa: E402

import parallel  # noqa: E402
import qd_records  # noqa: E402

SCHEMA = "qd-live-noise-sim-v1"
CHIP = mesh_lib.CHIP
MODES = mesh_lib.MODES
ARMS = ("ideal", "noise", "noise_eff", "noise_dark", "noise_eff_dark")
COLLAPSE_TVD = 0.3
DIGITS = 6


class SimError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SimError(message)


@dataclass(frozen=True)
class Perfs:
    """Published figures of one platform read, as fractions and per-second rates."""

    hom: float
    g2: float
    transmittance: float
    clock_mhz: float
    t_out: tuple[float, ...]
    dark_per_s: tuple[float, ...]


def read_perfs(path: Path) -> Perfs:
    """Figures from a catalogue (processors[CHIP].perfs), a submission (perfs_at_plan) or a bare perfs record."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if "processors" in data:
        perfs = data["processors"][CHIP]["perfs"]
    elif "perfs_at_plan" in data:
        perfs = data["perfs_at_plan"]
    elif "perfs" in data:
        perfs = data["perfs"]
    else:
        raise SimError(f"{path.name} holds no perfs record")
    for key in (
        "HOM (%)",
        "g2 (%)",
        "Transmittance (%)",
        "Clock (MHz)",
        "Dark counts (detection/s)",
        "Transmission per mode (%)",
    ):
        require(key in perfs, f"{path.name}: the perfs record lacks {key}")
    require("t_out" in perfs["Transmission per mode (%)"], f"{path.name}: the perfs record lacks t_out")
    t_out = perfs["Transmission per mode (%)"]["t_out"]
    dark = perfs["Dark counts (detection/s)"]
    require(len(t_out) == MODES and len(dark) == MODES, f"{path.name}: per-mode figures do not span {MODES} modes")
    return Perfs(
        hom=float(perfs["HOM (%)"]) / 100,
        g2=float(perfs["g2 (%)"]) / 100,
        transmittance=float(perfs["Transmittance (%)"]) / 100,
        clock_mhz=float(perfs["Clock (MHz)"]),
        t_out=tuple(float(v) for v in t_out),
        dark_per_s=tuple(float(v) for v in dark),
    )


def newest_catalogue(runs: Path) -> Path:
    """The platform-before catalogue of the newest run directory that lists CHIP."""
    found = []
    for path in sorted(runs.glob("*/platform-before/catalogue.json")):
        if CHIP in json.loads(path.read_text(encoding="utf-8")).get("processors", {}):
            found.append(path)
    require(bool(found), f"no catalogue under {runs.name} lists {CHIP}")
    return found[-1]


def noise_parameters(perfs: Perfs) -> dict[str, float]:
    """The NoiseModel fields the server recorded for a job: g2, indistinguishability and transmittance."""
    return {
        "g2": perfs.g2,
        "indistinguishability": perfs.hom,
        "transmittance": perfs.transmittance,
    }


def efficiencies(perfs: Perfs) -> list[float]:
    top = max(perfs.t_out)
    return [v / top for v in perfs.t_out]


def beam_splitter_text() -> str:
    from perceval.components import BS
    from perceval.serialization import serialize

    return str(serialize(BS()))


def one_click_distribution(
    input_text: str, circuit_text: str, noise: dict[str, float] | None, weights: list[float] | None
) -> dict[str, Any]:
    """Exact one-click probabilities per mode, conditional on at least one detected photon.

    noise carries the NoiseModel fields as noise_parameters names them, or hom, g2 and transmittance
    for a hand-built fixture; weights set one threshold detector efficiency per mode.
    """
    import perceval as pcvl

    circuit = native.circuit_from_text(circuit_text)
    model = None
    if noise is not None:
        model = pcvl.NoiseModel(
            indistinguishability=noise.get("indistinguishability", noise.get("hom")),
            g2=noise["g2"],
            transmittance=noise["transmittance"],
        )
    processor = pcvl.Processor("SLOS", circuit, noise=model)
    for mode in range(circuit.m):
        efficiency = 1.0 if weights is None else weights[mode]
        processor.add(mode, pcvl.Detector.ppnr(1, 1, efficiency))
    processor.min_detected_photons_filter(1)
    occupation = [int(v) for v in input_text.rsplit("|", 1)[1].rstrip(">").split(",")]
    processor.with_input(pcvl.BasicState(occupation))
    answer = processor.probs()
    single = [0.0] * circuit.m
    multi = 0.0
    for state, probability in answer["results"].items():
        if state.n == 1:
            single[list(state).index(1)] += float(probability)
        else:
            multi += float(probability)
    return {"p": single, "multi": multi, "global_perf": float(answer["global_perf"])}


def arm_inputs(arm: str, perfs: Perfs) -> tuple[dict[str, float] | None, list[float] | None, bool]:
    require(arm in ARMS, f"unknown arm {arm}")
    noisy = arm != "ideal"
    return (
        noise_parameters(perfs) if noisy else None,
        efficiencies(perfs) if "eff" in arm else None,
        "dark" in arm,
    )


def simulate_arm(arm: str, circuit: str, input_text: str, perfs: Perfs) -> dict[str, Any]:
    noise, weights, _ = arm_inputs(arm, perfs)
    return one_click_distribution(input_text, circuit, noise, weights)


@dataclass(frozen=True)
class Entry:
    """Plain inputs of one served entry's reading; the pool pickles it."""

    index: int
    circuit: str
    input_text: str
    reference_text: str
    reference: int
    samples: int
    served_perf: float
    low: int
    width: int
    labels: tuple[int, ...]
    arms: tuple[str, ...]
    perfs: Perfs


def read_entry(item: Entry) -> dict[str, dict[str, dict[str, Any]]]:
    """Every arm's distribution and cone reading of one served entry, with the served input and the block's
    reference input."""
    elements = mesh_lib.decode(item.circuit)
    arch = mesh_lib.run_architecture(elements)
    phases = mesh_lib.mesh_phases(arch, elements)
    served_mode = cone_lib.source_mode(item.input_text)
    inputs = [("served_input", item.input_text, served_mode)]
    if served_mode != item.reference:
        inputs.append(("reference_input", item.reference_text, item.reference))
    arms: dict[str, dict[str, dict[str, Any]]] = {}
    for arm in item.arms:
        _, _, dark = arm_inputs(arm, item.perfs)
        for which, text, source in inputs:
            distribution = simulate_arm(arm, item.circuit, text, item.perfs)
            counts, total = expected_counts(distribution, item.samples, item.served_perf, item.perfs, dark)
            reading = cone_lib.cell(
                counts,
                total,
                arch,
                phases,
                source,
                item.low,
                item.width,
                list(item.labels),
                item.served_perf,
                item.perfs.clock_mhz,
            )
            out = {key: reading[key] for key in KEEP}
            out["simulated_global_perf"] = distribution["global_perf"]
            out["multi_click_mass"] = distribution["multi"]
            arms.setdefault(arm, {})[which] = out
    for pair in arms.values():
        pair.setdefault("reference_input", pair["served_input"])
    return arms


def expected_counts(
    distribution: dict[str, Any], samples: int, served_perf: float, perfs: Perfs, dark: bool
) -> tuple[list[int], int]:
    """Expected one-click counts and the sample total of an arm; dark clicks add rate x pulses / clock per mode."""
    pulses = samples / served_perf
    counts = [samples * p for p in distribution["p"]]
    total = float(samples)
    if dark:
        for mode, rate in zip(range(len(counts)), perfs.dark_per_s, strict=False):
            extra = rate * pulses / (perfs.clock_mhz * 1e6)
            counts[mode] += extra
            total += extra
    return [int(round(c)) for c in counts], int(round(total))


def round_tree(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, DIGITS)
    if isinstance(value, dict):
        return {k: round_tree(v) for k, v in value.items()}
    if isinstance(value, list):
        return [round_tree(v) for v in value]
    return value


KEEP = (
    "in_block",
    "in_block_cone",
    "tvd_cone_from_ideal",
    "cone_share",
    "n_block",
    "n_off_cone",
    "one_click_samples",
    "shot_floor",
)


def read_run(
    run: Path, perfs: Perfs, arms: tuple[str, ...] = ARMS, only: tuple[int, ...] | None = None
) -> dict[str, Any]:
    """Simulate the entries of a retained run (all, or the indices in only) under each arm and set the readings
    beside the retained ones."""
    retained = cone_lib.run_cells(run)
    records = qd_records.load_run(run)
    qd_records.validate_run(records)
    manifest = records.json_of("cases.json")
    (block,) = manifest["blocks"]
    low, width = block["offset"], len(block["roles"])
    labels = [low + k for k, role in enumerate(block["roles"]) if role.startswith("label")]
    reference = block["photons"][0]
    inner = mesh_lib.raw_result(run)
    served = inner.get("results_list") or [inner]
    require(len(served) == len(retained), "the retained cells and the served entries differ in number")
    chosen = range(len(served)) if only is None else only
    items: list[Entry] = []
    for index in chosen:
        entry = served[index]
        occupation = [0] * MODES
        occupation[reference] = 1
        items.append(
            Entry(
                index=index,
                circuit=entry["computed_circuit"],
                input_text=entry["computed_input"],
                reference_text=":PCVL:BasicState:|" + ",".join(str(v) for v in occupation) + ">",
                reference=reference,
                samples=retained[index]["samples"],
                served_perf=float(entry["physical_perf"]),
                low=low,
                width=width,
                labels=tuple(labels),
                arms=arms,
                perfs=perfs,
            )
        )
    readings = parallel.ordered_map(read_entry, items, min_items=2)
    rows: list[dict[str, Any]] = []
    for item, arm_readings in zip(items, readings, strict=True):
        row: dict[str, Any] = {
            "name": retained[item.index]["name"],
            "mesh_sha256": retained[item.index]["mesh_sha256"],
            "input_mode": cone_lib.source_mode(item.input_text),
            "served_physical_perf": round(item.served_perf, 9),
            "retained": {key: retained[item.index][key] for key in KEEP},
            "arms": arm_readings,
        }
        rows.append(row)
    return round_tree({"run": run.name, "entries": rows, "summary": summarize(rows, arms)})


def summarize(rows: list[dict[str, Any]], arms: tuple[str, ...]) -> dict[str, Any]:
    collapsed = [r for r in rows if (r["retained"]["tvd_cone_from_ideal"] or 0.0) >= COLLAPSE_TVD]
    verdicts: dict[str, str] = {}
    for arm in arms:
        if not collapsed:
            verdicts[arm] = "no_collapse_in_run"
            continue
        reproduced = all(
            (r["arms"][arm]["served_input"]["tvd_cone_from_ideal"] or 0.0) >= COLLAPSE_TVD for r in collapsed
        )
        verdicts[arm] = "reproduces" if reproduced else "does_not_reproduce"
    groups: dict[tuple[str, int], list[dict[str, Any]]] = {}
    for r in rows:
        groups.setdefault((r["mesh_sha256"], r["input_mode"]), []).append(r)
    spreads = []
    for (mesh, source), members in sorted(groups.items()):
        observed = [m["retained"]["tvd_cone_from_ideal"] or 0.0 for m in members]
        predicted = {
            arm: [m["arms"][arm]["served_input"]["tvd_cone_from_ideal"] or 0.0 for m in members] for arm in arms
        }
        spreads.append(
            {
                "mesh_sha256": mesh,
                "input_mode": source,
                "entries": len(members),
                "observed_tvd_spread": max(observed) - min(observed),
                "predicted_tvd_spread": {arm: max(v) - min(v) for arm, v in predicted.items()},
            }
        )
    return {
        "collapse_tvd_threshold": COLLAPSE_TVD,
        "collapsed_entries": len(collapsed),
        "collapse_verdicts": verdicts,
        "same_mesh_groups": spreads,
    }


def record(runs: list[Path], perfs_path: Path | None, runs_dir: Path | None) -> dict[str, Any]:
    out: list[dict[str, Any]] = []
    sources = []
    for run in runs:
        if perfs_path is not None:
            path = perfs_path
        elif runs_dir is not None:
            path = newest_catalogue(runs_dir)
        else:
            path = run / "submission.json"
        sources.append({"run": run.name, "perfs": path.name, "sha256": mesh_lib.sha256(path)})
        out.append(read_run(run, read_perfs(path)))
    return {"schema": SCHEMA, "arms": list(ARMS), "perfs_sources": sources, "runs": out}


def dump(value: dict[str, Any]) -> str:
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def self_test() -> int:
    perfs = Perfs(0.583, 0.011, 0.0269, 4.94, (100.0,) * MODES, (0.0,) * MODES)
    require(noise_parameters(perfs)["indistinguishability"] == 0.583, "noise parameters")
    require(efficiencies(perfs) == [1.0] * MODES, "efficiencies")
    bs = beam_splitter_text()
    ideal = one_click_distribution("|1,0>", bs, None, None)
    require(abs(ideal["p"][0] - 0.5) < 1e-9 and ideal["multi"] == 0.0, "beam splitter splits one photon evenly")
    lossy = one_click_distribution("|1,0>", bs, {"hom": 1.0, "g2": 0.2, "transmittance": 0.1}, [1.0, 0.5])
    require(lossy["p"][0] > lossy["p"][1] and lossy["multi"] > 0.0, "a weaker detector and a g2 component register")
    counts, total = expected_counts(ideal, 1000, 0.01, Perfs(1, 0, 1, 1.0, (1.0,) * MODES, (10.0,) * MODES), True)
    require(total > 1000 and counts[0] > 500, "dark clicks add counts")
    print("qd_live_noise_sim self-test passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", nargs="+", metavar=("OUT", "RUN"))
    parser.add_argument("--check", nargs="+", metavar=("OUT", "RUN"))
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--perfs", type=Path, help="catalogue, submission or perfs JSON for every run")
    parser.add_argument("--newest-catalogue", type=Path, metavar="RUNS_DIR")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    mode = args.write or args.check
    if not mode or len(mode) < 2:
        parser.error("--write or --check takes OUT and at least one RUN")
    out, runs = Path(mode[0]), [Path(r) for r in mode[1:]]
    text = dump(record(runs, args.perfs, args.newest_catalogue))
    if args.write:
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
        return 0
    if out.read_text(encoding="utf-8") != text:
        print(f"{out} differs from the recomputed record", file=sys.stderr)
        return 1
    print(f"{out} matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
