"""Control the evidence boundary between TESS headers and detector pixels."""

from __future__ import annotations

import importlib.util
import json
import re
import runpy
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
from typing import Any
from unittest.mock import Mock, patch
from zipfile import ZipFile

from astropy.io import fits

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "docs/evidence/tess-tglc-star-model/survey-response/median-covariance/full_arc.py"
)
SPEC = importlib.util.spec_from_file_location("tess_full_arc_test", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise ImportError(f"Cannot load the TESS full-arc runner from {SCRIPT}")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


def mast_row(sector: int, start: float, end: float) -> dict[str, int | float | str]:
    return {
        "obs_id": f"tess-s{sector:04d}-1-4",
        "obs_collection": "TESS",
        "dataproduct_type": "image",
        "calib_level": 3,
        "t_min": start,
        "t_max": end,
        "span_days": end - start,
    }


class TestFullArcAdmission(unittest.TestCase):
    def test_observation_requires_a_complete_exact_lookup(self) -> None:
        row = mast_row(112, 5000.0, 5026.0)
        answer = {"status": "COMPLETE", "paging": {"rowsFiltered": 1}, "data": [row]}
        self.assertEqual(RUNNER.observation_row(answer, "tess-s0112-1-4"), row)
        with self.assertRaisesRegex(ValueError, "incomplete or ambiguous"):
            RUNNER.observation_row({**answer, "paging": {"rowsFiltered": 2}}, "tess-s0112-1-4")
        with self.assertRaisesRegex(ValueError, "different observation or product"):
            RUNNER.observation_row(answer, "tess-s0113-1-4")

    def test_observation_rejects_malformed_records(self) -> None:
        row = mast_row(112, 5000.0, 5026.0)
        replies: tuple[object, ...] = (
            [],
            {"status": "COMPLETE", "paging": None, "data": [row]},
            {"status": "COMPLETE", "paging": {"rowsFiltered": True}, "data": [row]},
            {"status": "COMPLETE", "paging": {"rowsFiltered": 1}, "data": [None]},
            {"status": "COMPLETE", "paging": {"rowsFiltered": 1}, "data": [{**row, "t_min": False}]},
        )
        for reply in replies:
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                RUNNER.observation_row(reply, "tess-s0112-1-4")

    def test_opened_sector_refuses_fresh_mode(self) -> None:
        with TemporaryDirectory() as folder, patch.object(RUNNER, "observation") as query:
            out = Path(folder) / "fresh"
            with self.assertRaisesRegex(ValueError, "fresh test requires"):
                RUNNER.run(111, False, out, True)
            self.assertFalse(out.exists())
            query.assert_not_called()

    def test_metadata_rejection_has_no_s3_stage(self) -> None:
        for sector, expanded, coverage in ((112, False, None), (111, True, mast_row(111, 0.0, 19.9))):
            with (
                self.subTest(sector=sector),
                TemporaryDirectory() as folder,
                patch.object(RUNNER, "observation", return_value=coverage),
                patch.object(RUNNER, "unpack") as unpack,
            ):
                out = Path(folder) / "rejected"
                self.assertEqual(RUNNER.run(sector, expanded, out, True), RUNNER.REJECTED)
                self.assertEqual(json.loads((out / "admission.json").read_bytes())["state"], "rejected")
                unpack.assert_not_called()

    def check_header_stage(self, defect: str | None, out: Path) -> None:
        keys = [f"frame-{index}" for index in range(148)]

        def midpoint_ranks(size: int, count: int) -> list[int]:
            return [(2 * index + 1) * size // (2 * count) for index in range(count)]

        adapter = SimpleNamespace(
            CAMERA=1,
            CCD=4,
            COLUMNS=(896, 1184, 1472, 1760),
            ROW=1536,
            SIZE=64,
            BUCKET="https://example.invalid/",
            HEADER_SAMPLE=144,
            FRAMES=48,
            CONNECTIONS=[],
            list_sector=lambda sector, pool: keys,
            midpoint_ranks=midpoint_ranks,
        )
        sampled_keys = [keys[index] for index in midpoint_ranks(148, 144)]
        clean = [key for key in sampled_keys if int(key[6:]) % 4 != 0]
        selected_keys = [clean[index] for index in midpoint_ranks(len(clean), 48)]
        seen: list[str] = []

        def header_only(acquire: object, sector: int, key: str) -> Any:
            self.assertEqual(sector, 112)
            seen.append(key)
            i = int(key[6:])
            start = 5000 + i * (0.08 if defect == "short" else 0.2)
            bad_cadence = defect == "late cadence" and key == selected_keys[-1]
            bad_quality = defect == "late quality" and i >= 45
            bad_shape = defect == "wrong footprint" and key == selected_keys[-1]
            bad_scaling = defect == "non-unit scale" and key == selected_keys[-1]
            header = {
                "TSTART": start,
                "TSTOP": start + (600 if bad_cadence else 200) / 86400,
                "EXPOSURE": 0.0018,
                "BUNIT": "electrons/s",
                "BSCALE": 2 if bad_scaling else 1,
                "NAXIS1": 1700 if bad_shape else 2136,
                "NAXIS2": 2078,
            }
            return RUNNER.Frame(key, int(i % 4 == 0 or bad_quality), header, 2880)

        def score_admitted(
            acquire: Any,
            verified: Any,
            pool: Any,
            experiment_dir: Path,
            output: Path,
            receipt: Any,
            sampled: Any,
            selected: Any,
        ) -> None:
            persisted = json.loads((output / "admission.json").read_bytes())
            self.assertEqual(persisted["state"], "admitted")
            self.assertEqual(persisted["mode"], "fresh-transfer")
            self.assertEqual([row["key"] for row in persisted["selected"]], selected_keys)
            self.assertEqual([frame.key for frame in selected], selected_keys)
            self.assertEqual(persisted["cutoffs"]["finite-covariance-strict"], 8.036912423952945)

        with (
            patch.object(RUNNER, "observation", return_value=mast_row(112, 5000, 5030)),
            patch.object(RUNNER, "unpack", side_effect=lambda root, verified: root),
            patch.object(RUNNER.importlib, "import_module", return_value=adapter),
            patch.object(RUNNER, "header_only", side_effect=header_only),
            patch.object(RUNNER, "score_admitted", side_effect=score_admitted) as scorer,
        ):
            self.assertEqual(RUNNER.run(112, False, out, True), 0 if defect is None else RUNNER.REJECTED)
        self.assertEqual(sorted(seen), sorted(sampled_keys))
        self.assertEqual(scorer.call_count, int(defect is None))
        self.assertEqual(
            json.loads((out / "admission.json").read_bytes())["state"],
            "admitted" if defect is None else "rejected",
        )

    def test_header_stage_seals_before_scoring(self) -> None:
        for defect in (None, "short", "late quality", "late cadence", "wrong footprint", "non-unit scale"):
            with self.subTest(defect=defect), TemporaryDirectory() as folder:
                self.check_header_stage(defect, Path(folder) / "result")

    def test_native_fits_validation_uses_real_header_parser(self) -> None:
        key = "tess/public/ffi/s0111/2026/330/1-4/tess2026330090544-s0111-1-4-0313-s_ffic.fits"
        with TemporaryDirectory() as folder, ZipFile(SCRIPT.with_name("replay-sources.zip")) as sources:
            fixture = Path(folder) / "tess_ffi_strips.py"
            fixture.write_bytes(sources.read(fixture.name))
            sibling = ModuleType("blind_s19_cross_data")
            for name in ("SCIENCE_COLUMNS", "SCIENCE_ROWS", "bin_labels", "write_cutout"):
                setattr(sibling, name, None)
            with patch.dict(sys.modules, {"blind_s19_cross_data": sibling}), patch.object(sys, "path", sys.path[:]):
                parser = runpy.run_path(str(fixture))["parse_headers"]
            acquire = SimpleNamespace(parse_headers=parser, byte_range=None)
            for defect in (None, "sector", "quality", "axis", "xtype", "bool scale", "null unit"):
                primary = fits.PrimaryHDU().header
                if defect == "sector":
                    primary["SECTOR"] = 112
                image = fits.Header(
                    {
                        "XTENSION": "BINTABLE" if defect == "xtype" else "IMAGE",
                        "BITPIX": -32,
                        "NAXIS": 2,
                        "NAXIS1": 2136.0 if defect == "axis" else 2136,
                        "NAXIS2": 2078,
                        "PCOUNT": 0,
                        "GCOUNT": 1,
                        "CAMERA": 1,
                        "CCD": 4,
                        "DQUALITY": 0.5 if defect == "quality" else 0,
                        "BSCALE": True if defect == "bool scale" else 1,
                        "BUNIT": None if defect == "null unit" else "electrons/s",
                        "TSTART": 5000.0,
                        "TSTOP": 5000.0 + 200 / 86400,
                        "EXPOSURE": 0.0018,
                    }
                )
                data = (primary.tostring() + image.tostring()).encode("ascii")
                with (
                    self.subTest(defect=defect),
                    patch.object(
                        acquire, "byte_range", side_effect=lambda _, z, n, data=data: data[z : z + n]
                    ) as read_range,
                ):
                    if defect in {"sector", "xtype", "quality"}:
                        with self.assertRaisesRegex(ValueError, "Unexpected (primary )?FITS"):
                            RUNNER.header_only(acquire, 111, key)
                    else:
                        frame = RUNNER.header_only(acquire, 111, key)
                        self.assertEqual(frame.offset, 5760)
                        self.assertEqual([call.args[1] for call in read_range.call_args_list], [0, 2880])
                        if defect is not None:
                            short = SimpleNamespace(
                                HEADER_SAMPLE=1,
                                FRAMES=1,
                                midpoint_ranks=lambda *_: [0],
                                COLUMNS=(896,),
                                ROW=1536,
                                SIZE=64,
                            )
                            with self.assertRaisesRegex(RUNNER.Rejected, "footprint|scaling|units"):
                                RUNNER.selected_frames(short, [frame])

    def test_invalid_donor_stops_before_s3(self) -> None:
        verified = runpy.run_path(str(SCRIPT.with_name("check.py")))
        with (
            TemporaryDirectory() as folder,
            patch.object(RUNNER.runpy, "run_path", return_value=verified),
            patch.dict(verified, check_pixels=Mock(side_effect=ValueError("donor differs"))),
            patch.object(RUNNER, "observation", return_value=mast_row(112, 5000, 5030)),
            patch.object(RUNNER, "unpack") as unpack,
        ):
            with self.assertRaisesRegex(ValueError, "donor differs"):
                RUNNER.run(112, False, Path(folder) / "fresh", True)
            unpack.assert_not_called()

    def test_changed_admission_receipt_stops_before_band_reads(self) -> None:
        with TemporaryDirectory() as folder:
            out = Path(folder)
            RUNNER.save(out / "admission.json", {"state": "rejected", "sector": 112})
            with self.assertRaisesRegex(ValueError, "Admission receipt differs"):
                RUNNER.score_admitted(None, {}, None, out, out, {"state": "admitted", "sector": 112}, [], [])

    def test_expanded_arc_overlap_survives_a_new_processing_version(self) -> None:
        old = json.loads((SCRIPT.parent / "s111.json").read_bytes())
        keys = [row["key"] for row in old["receipts"]]
        replacement = re.sub(r"-[0-9]{4}-s_ffic\.fits$", "-9999-s_ffic.fits", keys[0])
        self.assertNotEqual(replacement, keys[0])
        sample = [RUNNER.Frame(key, 0, {}, 2880) for key in [replacement, *keys[1:]]]
        overlap = RUNNER.diagnostic_overlap(sample, old)
        self.assertEqual(len(overlap["shared_cadences"]), 48)
        self.assertEqual(overlap["shared_exact_keys"], 47)
        self.assertEqual(len(overlap["changed_versions"]), 1)
        self.assertEqual(overlap["new_to_selected_sample"], [])
