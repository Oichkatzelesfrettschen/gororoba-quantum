"""Small exact laws, mutations and a scalar reference for the sliding decoder."""

import sys
from itertools import product
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gororoba_quantum"))
import gram_archive as archive  # noqa: E402
import gram_decoder as gd  # noqa: E402
import pathion_gram_moment_tower as tower  # noqa: E402


def test_signed_phase_family() -> None:
    for a, b, c, d in product((1, -1), repeat=4):
        for phase in (1, -1, 1j, -1j):
            left = np.diag([a, d])
            right = phase * np.array([[0, b], [c, 0]])
            truth = a * d == phase**2 * b * c
            counts = []
            for r, s in product((1, -1), repeat=2):
                k = (left + r * right).conj().T @ (left + s * right) / 4
                counts.extend((4 * abs(k.T.ravel()) ** 2).tolist())
            gd.require(all(v in (0, 1) for v in counts), "ideal support")
            result = gd.decode(list(map(int, counts)))
            label = "aligned" if truth else "misaligned"
            gd.require(
                result.labels == (label,) * 3 and result.abstentions == 4 and result.forbidden == result.residual == 0,
                "law",
            )
            gd.require(result.spectrum[12 if truth else 15] == 8, "signal")


def test_ties_and_inversions() -> None:
    tied = gd.decode_words(["0000"] * 3 + ["1100"] * 3 + ["0100"] * 2)
    gd.require(tied.labels == ("tie",) * 3 and tied.abstentions == 8 and tied.forbidden == 2, "ties")
    for word in range(16):
        a = gd.decode_words([gd.WORDS[word]])
        b = gd.decode_words([gd.WORDS[word ^ 4]])
        gd.require(a.scores[2] == -b.scores[2], "selector reversal")
        gd.require(gd.transform(a.spectrum) == tuple(16 * int(i == word) for i in range(16)), "inverse")
    # Mixture parameter 1/2 has zero residual. Moving mass within a parity class preserves all scores.
    law = [int(i >> 2 in (0, 3)) + int(i.bit_count() % 2 == 0) for i in range(16)]
    model = gd.decode(law)
    law[0] -= 1
    law[3] += 1
    damaged = gd.decode(law)
    gd.require(model.scores == damaged.scores and model.residual == 0 and damaged.residual == 128, "blind shift")


@pytest.mark.parametrize("counts", [[0] * 16, [1] * 15, [2] * 15 + [-1], [True] * 16, [1.0] * 16])
def test_invalid_counts(counts: list[int]) -> None:
    with pytest.raises(ValueError):
        gd.decode(counts)


def test_windows() -> None:
    words = list(gd.WORDS) + ["0001", "0001", "1111", "0101"]
    for truth in (False, True):
        result = gd.scan(gd.words_to_indices(words), truth, list(range(1, len(words) + 1)))
        for k in range(1, len(words) + 1):
            decisions = [gd.decode_words(words[i : i + k]) for i in range(len(words) - k + 1)]
            for j, rule in enumerate(gd.RULES):
                margins = [d.scores[j] * (1 if truth else -1) for d in decisions]
                gd.require(
                    result[str(k)][rule]
                    == [sum(x < 0 for x in margins), margins.count(0), min(margins), margins.index(min(margins))],
                    "offset",
                )
    with pytest.raises(ValueError):
        gd.scan(gd.words_to_indices(words), True, [0])


def test_register_integrity() -> None:
    reg = {"num_bits": 4, "num_shots": 2, "bitstrings": ["0001", "1000"]}
    row = {"registers": {"a": reg, "b": reg}}
    gd.require(archive.registers(row, ["a", "b"], 2).tolist() == [[1, 8], [1, 8]], "raw")
    for names in (["b"], ["a", "a"], ["a", "b", "b"]):
        with pytest.raises(ValueError):
            archive.registers(row, names, 2)
    with pytest.raises(ValueError):
        archive.registers(row, ["a", "b"], 3)
    for words in ([""], ["0102"], ["000"], ["10001"], []):
        with pytest.raises(ValueError):
            gd.decode_words(words)


def test_nullity_normalization() -> None:
    cells = {}
    for b in tower.basis_blocks():
        mask = 12 if tower.aligned(b) else 15
        # Uniform admixture attenuates the nonconstant coefficient from one to one half.
        cells[b.name + "_p2"] = dict(
            aligned=tower.aligned(b), words=32, walsh=gd.decode([2 + v for v in gd.WALSH[mask]]).spectrum
        )
    rows = archive.operand_estimates(cells)
    for row in rows.values():
        gd.require(row["normalized"] == str(row["ideal"]), "shared attenuation")
    for c in cells.values():
        c["walsh"] = gd.decode([2] * 16).spectrum
    gd.require(all(row["normalized"] is None for row in archive.operand_estimates(cells).values()), "zero signal")


def test_interior_mixture_and_selector_leakage() -> None:
    # Half aligned with unequal parity gains 1 and 1/2 gives a normalized estimate of 2/3.
    counts = [4 + 2 * a + b for a, b in zip(gd.WALSH[12], gd.WALSH[15], strict=True)]
    w = gd.decode(counts).spectrum
    estimate = archive.ratios({"m": (w[12], w[15])}, {"op": ["m"]})["op"]
    gd.require(estimate is not None and 3 * estimate == 2, "unequal gains")
    gd.require(archive.ratios({"m": (-1, 0)}, {"op": ["m"]})["op"] is None, "negative denominator")


def test_archive_mutants(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import hashlib
    import json

    job = "sample"
    directory = tmp_path / "raw" / job
    directory.mkdir(parents=True)
    members = []
    pubs = []
    files = {}
    measured = {}
    executed = {}
    summary: dict[str, float] = {}
    first = tower.basis_blocks()[0].name + "_p2"
    names = [b.name + suffix for b in tower.basis_blocks() for suffix in ("_p1", "_p2")] + [first + "_isolated"]
    sites = [0, 1, 2, 3]

    def save(file: str, value: object) -> None:
        raw = json.dumps(value).encode()
        (directory / file).write_bytes(raw)
        files[file] = hashlib.sha256(raw).hexdigest()

    family = "pathion_gram_moment_basis"
    for i, key in enumerate(names):
        ref = key.endswith("_isolated")
        members.append(dict(name=key, reference=ref, replica_qubits=[sites], replica_prefixes=["r0_"]))
        component = dict(
            member=key, group=family, reference=ref, physical_qubits=sites, registers_by_replica=[["g0_r0_c"]]
        )
        pubs.append(dict(name=key, components=[component]))
        executed[key] = dict(pub=key, shots=2, calibration_changed_during_shots=False)
        words = [gd.WORDS[i % 4], gd.WORDS[4 + i // 4]]
        measured[key] = [[words.count(w) / 2 for w in gd.WORDS]]
        summary[key] = 0.5
        reg = dict(num_bits=4, num_shots=2, bitstrings=words)
        save(f"pub_{i:02d}.json", dict(pub_index=i, pub_name=key, registers={"g0_r0_c": reg}))
    save("result_metadata.json", dict(shots=2))
    (directory / "acquisition-index.json").write_text(json.dumps(dict(job_id=job, files=files)))
    rep = dict(index=0, prefix="r0_", initial_layout=sites, physical_qubits=sites)
    group = dict(group=family, backend="fixture", replicas=[rep], members=members)
    plan = dict(
        groups=[group], state="submitted", submission=dict(jobs=[dict(job_id=job)]), shots=2, execution_pubs=pubs
    )
    data = dict(
        job_id=job,
        group=family,
        backend="fixture",
        executed=executed,
        measured=measured,
        measured_statistics=dict(summary_per_replica=[summary]),
    )
    meta = dict(submission_complete=True, jobs={job: {}})
    (tmp_path / "collect.json").write_text(json.dumps([meta, data]))
    record = tmp_path / "record.json"
    record.write_text(json.dumps(plan))
    sample = archive.read(tmp_path)
    gd.require(len(sample.samples) == 33, "fixture")
    with pytest.raises(ValueError, match="exclusions"):
        archive.analyze(sample, [0], [1])
    result = archive.analyze(sample, [], [1])
    gd.require(len(result["patterns"]) == 16, "coverage")
    with monkeypatch.context() as m:
        original_label = tower.aligned
        m.setattr(tower, "aligned", lambda block: not original_label(block))
        with pytest.raises(ValueError, match="determinant"):
            archive.analyze(sample, [], [1])
    sample.samples[names[0]][0, 0] = 15
    for name in names:
        if name.endswith("_p1"):
            sample.samples[name][:] = 15
    with pytest.raises(ValueError, match="basis exclusions"):
        archive.analyze(sample, [], [1])
    original = record.read_bytes()
    record.write_bytes(original.replace(b"g0_r0_c", b"g0_r1_c", 1))
    with pytest.raises(ValueError, match="register order"):
        archive.read(tmp_path)
    record.write_bytes(original)
    index = directory / "acquisition-index.json"
    pristine = index.read_bytes()
    pub = directory / "pub_00.json"
    backup = pub.read_bytes()
    changed = json.loads(backup)
    changed["registers"]["g0_r0_c"]["bitstrings"] = ["0000", "0001"]
    save("pub_00.json", changed)
    index.write_text(json.dumps(dict(job_id=job, files=files)))
    with pytest.raises(ValueError, match="histogram"):
        archive.read(tmp_path)
    save("pub_00.json", json.loads((directory / "pub_01.json").read_bytes()))
    index.write_text(json.dumps(dict(job_id=job, files=files)))
    with pytest.raises(ValueError, match="execution binding"):
        archive.read(tmp_path)
    index.write_bytes(pristine)
    pub.write_bytes(b"{}")
    with pytest.raises(ValueError, match="digest"):
        archive.read(tmp_path)
    pub.rename(tmp_path / "redirect")
    pub.symlink_to(tmp_path / "redirect")
    with pytest.raises(ValueError, match="redirected"):
        archive.read(tmp_path)


def test_variance_and_shape() -> None:
    hist = [[int(x == v) for x in range(16)] for v in (0, 1)]
    result = gd.diagnostics(hist, True)
    scatter = result["dispersion_n2"]
    gd.require(isinstance(scatter, list) and scatter[1] == 4 and result["words"] == 2, "pooled variance")
    with pytest.raises(ValueError):
        gd.decode_words({"0000": 12})  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="missing register"):
        archive.registers({"registers": {"c": {"bitstrings": ["0000"], "num_shots": 1}}}, ["c"], 1)


def test_bit_order_from_circuit() -> None:
    for block in tower.basis_blocks():
        law = tower.law(tower.moment_circuit(block, 2))
        result = gd.decode(np.rint(8 * law).astype(int).tolist())
        gd.require(result.residual == 0 and (result.scores[0] > 0) == tower.aligned(block), "circuit label")
        if tower.aligned(block):
            # Exchange selector 2 with data. The selector correlation leaves its ideal axis.
            swap = [(i & 10) | ((i & 4) >> 2) | ((i & 1) << 2) for i in range(16)]
            gd.require(gd.decode(np.rint(8 * law[swap]).astype(int).tolist()).residual > 0, "bit permutation")
