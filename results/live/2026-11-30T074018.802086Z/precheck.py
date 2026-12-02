"""Pre-check of the twirl-target case: one ISA circuit for every arm, and each arm's decoupling schedule.

For each binding dry run of the case, read its ISA archive, rebuild the program the executor would submit through
live_run.configure_sampler and qiskit_ibm_runtime.executor_sampler.prepare (as scripts/retain_submitted_program.py
does) under the backend's Target at the time of this check, and record per arm: whether every PUB's per-qubit cz
partner order equals the baseline's, the decoupling pulses (x gates beside a delay on their own qubit), the total
delay on measured qubits, and the parameter count of the templates. Needs the service for the backend; submits nothing.
"""

import io
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from qiskit import qpy  # noqa: E402
from qiskit_ibm_runtime import QiskitRuntimeService  # noqa: E402
from qiskit_ibm_runtime.executor_sampler.prepare import prepare  # noqa: E402

import ibm_account  # noqa: E402
import live_run  # noqa: E402
import parallel  # noqa: E402
import run_archive  # noqa: E402

ARMS = {
    "baseline": "2026-11-30T074018.802086Z",
    "dd": "2026-11-30T074110.044558Z",
    "dd-twirl-gates": "2026-11-30T074201.118187Z",
    "dd-twirl-measure": "2026-11-30T074251.004108Z",
    "dd-twirl-all": "2026-11-30T074340.429803Z",
}


def partners(circuit):
    out = {}
    for inst in circuit.data:
        if inst.operation.name == "cz":
            a, b = (circuit.find_bit(q).index for q in inst.qubits)
            out.setdefault(a, []).append(b)
            out.setdefault(b, []).append(a)
    return out


def schedule(circuit):
    measured = {circuit.find_bit(q).index for i in circuit.data if i.operation.name == "measure" for q in i.qubits}
    line = {q: [] for q in measured}
    delay = 0.0
    for inst in circuit.data:
        for qubit in inst.qubits:
            q = circuit.find_bit(qubit).index
            if q in line:
                line[q].append(inst.operation.name)
                if inst.operation.name == "delay":
                    delay += float(inst.operation.duration)
    pulses = sum(n == "x" and "delay" in ops[max(k - 1, 0) : k + 2] for ops in line.values() for k, n in enumerate(ops))
    return pulses, delay


def main() -> int:
    """With no arguments, check the 07:40Z dry runs; with OUT ARM=STAMP ..., check those runs and write OUT here."""
    arms, name = ARMS, "precheck.json"
    if len(sys.argv) > 1:
        name, arms = sys.argv[1], dict(pair.split("=", 1) for pair in sys.argv[2:])
    service = ibm_account.open_service(QiskitRuntimeService)
    backend = service.backend("ibm_kingston")
    result, reference = {}, None
    for arm, stamp in arms.items():
        run = ROOT / "results/live" / stamp
        record = json.loads((run / "record.json").read_text())
        isa = qpy.load(io.BytesIO(run_archive.read_archive(run, expected_sha256=run_archive.pointer_digest(run))))
        order = parallel.ordered_map(partners, list(isa), min_items=2)
        reference = reference or order
        policy = record["policy"]
        sampler = live_run.configure_sampler(
            backend, "static", policy.get("twirl"), policy.get("dd"), [], shots=record["shots"]
        )
        program, _ = prepare(list(isa), sampler.options, None, add_tags=False, backend=backend)
        templates = [getattr(item, "template", None) or item.circuit for item in program.items]
        sched = parallel.ordered_map(schedule, templates, min_items=2)
        result[arm] = {
            "run": f"results/live/{stamp}",
            "policy": {"dd": policy.get("dd"), "twirl": policy.get("twirl")},
            "isa_cz_partner_order_equals_baseline": [o == r for o, r in zip(order, reference, strict=True)],
            "item_kinds": dict(Counter(type(item).__name__ for item in program.items)),
            "template_parameters": sum(len(t.parameters) for t in templates),
            "dd_pulses": [p for p, _ in sched],
            "delay_total": [d for _, d in sched],
        }
        print(
            arm, result[arm]["item_kinds"], sum(result[arm]["dd_pulses"]), sum(result[arm]["delay_total"]), flush=True
        )
    out = Path(__file__).with_name(name)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
