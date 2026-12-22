"""Cayley-Dickson shuffle null of the CCD search: bin map, pair signs, static cancellation and mode parsing."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/cd-shuffle-null"))
import blind_search_ccd as ccd  # noqa: E402
import t4_full_analyze  # noqa: E402


class CdShuffle(unittest.TestCase):
    def test_map_is_an_involution_on_the_live_bins(self) -> None:
        for p in (1, 5, 64, 127):
            source, _ = ccd.cd_shuffle(140, p, signed=True)
            live = np.nonzero(source >= 0)[0]
            self.assertTrue(np.array_equal(source[source[live]], live))
            self.assertTrue(np.all(source[live] == live ^ p))
            self.assertGreaterEqual(len(live), 128)

    def test_pairs_carry_opposite_signs(self) -> None:
        for n, units in ((128, 128), (140, 128), (189, 256)):
            for p in range(1, units):
                source, sign = ccd.cd_shuffle(n, p, signed=True)
                live = np.nonzero(source >= 0)[0]
                self.assertTrue(np.all(sign[live] == -sign[source[live]]), (n, p))

    def test_signed_stack_cancels_a_static_residual_and_unsigned_keeps_it(self) -> None:
        n, side = 140, 6
        u = np.zeros((n, side, side))
        u[:, 2, 3] = 1.5
        f, w = u.copy(), np.ones_like(u)
        for signed, expected in ((True, 0.0), (False, None)):
            source, sign = ccd.cd_shuffle(n, 37, signed)
            u2, _, w2 = ccd.apply_cd_shuffle(u, f, w, source, sign)
            total = u2[:, 2, 3].sum()
            live = int((source >= 0).sum())
            self.assertAlmostEqual(total, 0.0 if expected is not None else 1.5 * live)
            self.assertEqual(int((w2[:, 2, 3] > 0).sum()), live)

    def test_unit_one_keeps_a_slow_mover_unsigned_and_cancels_it_signed(self) -> None:
        # The mover steps one pixel per two bins, so bins t and t XOR 1 share its pixel: the unsigned shuffle keeps
        # the whole track and the signed one cancels it pair by pair.
        n, side = 128, 80
        u = np.zeros((n, side, side))
        for t in range(n):
            u[t, 10, 5 + t // 2] = 1.0
        f, w = u.copy(), np.ones_like(u)
        on_track = {}
        for signed in (False, True):
            source, sign = ccd.cd_shuffle(n, 1, signed)
            u2, _, _ = ccd.apply_cd_shuffle(u, f, w, source, sign)
            on_track[signed] = sum(u2[t, 10, 5 + t // 2] for t in range(n))
        self.assertEqual(on_track[False], 128.0)
        self.assertEqual(on_track[True], 0.0)

    def test_signed_pullback_and_projection(self) -> None:
        from cd_core import basis, cd_multiply

        for n, p in ((8, 1), (140, 37)):
            dim = 1 << (n - 1).bit_length()
            u = np.arange(1.0, n + 1)[:, None, None]
            source, sign = ccd.cd_shuffle(n, p, True)
            forward = cd_multiply(dim, basis(dim, p), np.pad(u[:, 0, 0], (0, dim - n)).tolist())
            once = ccd.apply_cd_shuffle(u, 2 * u, 3 * u, source, sign)
            np.testing.assert_array_equal(once[0][:, 0, 0], -np.asarray(forward[:n]))
            np.testing.assert_array_equal(once[1][:, 0, 0], -2 * np.asarray(forward[:n]))
            np.testing.assert_array_equal(once[2][:, 0, 0], 3 * np.abs(forward[:n]))
            twice = ccd.apply_cd_shuffle(*once, source, sign)
            live = (source >= 0)[:, None, None] * u
            for actual, expected in zip(twice, (-live, -2 * live, 3 * live), strict=True):
                np.testing.assert_array_equal(actual, expected)

    def test_static_pixel_can_leak_on_a_moving_track(self) -> None:
        u = np.zeros((4, 1, 4))
        u[:, 0, 0] = 1
        v, _, _ = ccd.apply_cd_shuffle(u, u, np.ones_like(u), *ccd.cd_shuffle(4, 1, True))
        np.testing.assert_array_equal(v.sum(axis=0), np.zeros((1, 4)))
        self.assertEqual(sum(v[q, 0, q] for q in range(4)), 1.0)

    def test_retained_support_distribution(self) -> None:
        from collections import Counter

        # The searched cube holds 189 bins; the dated T4 records state 140.
        counts = Counter(int((ccd.cd_shuffle(189, p, False)[0] >= 0).sum()) for p in range(1, 256))
        self.assertEqual(counts, {188: 3, 186: 60, 128: 64, 122: 128})
        lost = [189 - int((ccd.cd_shuffle(189, p, False)[0] >= 0).sum()) for p in t4_full_analyze.UNITS]
        self.assertEqual(lost, [3, 3, 61, 61])
        counts = Counter(int((ccd.cd_shuffle(140, p, False)[0] >= 0).sum()) for p in range(1, 128))
        self.assertEqual(counts, {140: 3, 136: 12, 128: 112})

    def test_two_term_isometries_on_the_observed_prefix(self) -> None:
        from itertools import combinations

        from cd_core import cd_sign

        q = np.arange(256)
        self.assertEqual([i for i in range(1, 256) if np.all((q[:189] ^ i) < 189)], [])
        labels = [i for i in range(1, 256) if np.all((q[:140] ^ i) < 140)]
        self.assertEqual(labels, [1, 2, 3])
        for i, j in combinations(labels, 2):
            product = np.array([cd_sign(256, i, int(k)) * cd_sign(256, j, int(k)) for k in q])
            np.testing.assert_array_equal(product, -product[q ^ i ^ j])
            a, b = (ccd.cd_shuffle(140, p, True) for p in (i, j))
            left, right = (np.eye(140, dtype=int)[src] * sgn.astype(int)[:, None] for src, sgn in (a, b))
            for matrix in (left + right, left - right):
                np.testing.assert_array_equal(matrix.T @ matrix, 2 * np.eye(140, dtype=int))

    def test_zero_divisor_preserves_marginal_variances(self) -> None:
        rows = []
        for p in (1, 10):
            src, sign = ccd.cd_shuffle(16, p, True)
            rows.append(np.eye(16, dtype=int)[src] * sign.astype(int)[:, None])
        for matrix in (rows[0] + rows[1], rows[0] - rows[1]):
            twice_cov = matrix @ matrix.T
            np.testing.assert_array_equal(np.diag(twice_cov), np.full(16, 2))
            cross = twice_cov - 2 * np.eye(16, dtype=int)
            self.assertEqual(np.count_nonzero(cross), 8)
            self.assertEqual(np.linalg.matrix_rank(matrix), 12)
            for a in np.flatnonzero(cross.any(axis=1)):
                b = a ^ 1 ^ 10
                self.assertEqual(abs(cross[a, b]), 2)
                self.assertEqual(sorted([2 + cross[a, b], 2 - cross[a, b]]), [0, 4])

    def test_full_design_middle_rank_is_a_false_converse(self) -> None:
        cores = t4_full_analyze.CORES
        self.assertEqual(len(set(cores)), 56)
        self.assertTrue(all(i != j for i, j in cores))
        ref = dict.fromkeys(cores, 0.0)
        scores = {(core, p): float(p - 60) for core in cores for p in (9, 37, 83, 121)}
        result = t4_full_analyze.summarize(ref, scores)
        self.assertEqual(result["band"], "holds")
        self.assertEqual(result["histogram"], [0, 0, 56, 0, 0])
        self.assertTrue(np.isnan(result["correlation"]))
        self.assertEqual(result["ties"], 0)
        self.assertEqual(result["per_unit"], {9: 1, 37: 1, 83: 0, 121: 0})
        tied = t4_full_analyze.summarize(ref, scores | {(cores[0], 9): 0.0})
        self.assertEqual((tied["ties"], tied["histogram"]), (1, [0, 1, 55, 0, 0]))
        self.assertEqual(tied["per_unit"][9], 55 / 56)
        scores.pop((cores[-1], 121))
        with self.assertRaises(KeyError):
            t4_full_analyze.summarize(ref, scores)

    def test_full_design_rejects_ambiguous_input(self) -> None:
        row = {"core": "0,1", "statistic": "snr", "rank": "1", "value": "2"}
        for rows in ([], [row, row], [dict(row, value="nan")], [dict(row, value="inf")]):
            with self.assertRaises(SystemExit):
                t4_full_analyze.top(rows, (0, 1))
        decoys = [
            dict(row, rank="2", value="9"),
            dict(row, statistic="plain", value="8"),
            dict(row, core="1,0", value="7"),
        ]
        self.assertEqual(t4_full_analyze.top([*decoys, row], (0, 1)), 2.0)

    def test_full_design_bands_and_adjacency(self) -> None:
        cores, units = t4_full_analyze.CORES, t4_full_analyze.UNITS
        ref = dict.fromkeys(cores, 0.0)

        def family(below):
            return {
                (c, u): -1.0 if n * 4 + m < below else 1.0 for n, c in enumerate(cores) for m, u in enumerate(units)
            }

        # 224 comparisons: a mean within 0.094 of 0.5 is a count of 91 to 133, one past 0.141 a count to 80 or from 144.
        for below, band in (
            (80, "fails"),
            (81, "inconclusive"),
            (90, "inconclusive"),
            (91, "holds"),
            (133, "holds"),
            (134, "inconclusive"),
            (143, "inconclusive"),
            (144, "fails"),
        ):
            result = t4_full_analyze.summarize(ref, family(below))
            self.assertEqual((result["band"], result["mean"]), (band, below / 224))
        # k is 4 on core rows 0 to 3 and 0 on rows 4 to 7, so 6 of the 84 adjacent pairs join unequal k.
        rank = {c: 4 if c[0] < 4 else 0 for c in cores}
        scores = {(c, u): -1.0 if m < rank[c] else 1.0 for c in cores for m, u in enumerate(units)}
        result = t4_full_analyze.summarize(ref, scores)
        pairs = [(rank[i, j], rank[a, b]) for i, j in cores for a, b in ((i + 1, j), (i, j + 1)) if (a, b) in rank]
        self.assertEqual((result["pairs"], len(pairs)), (84, 84))
        self.assertAlmostEqual(result["correlation"], np.corrcoef(np.array(pairs).T)[0, 1], places=12)
        for bad in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                t4_full_analyze.summarize(ref, scores | {(cores[0], 9): bad})
            with self.assertRaises(ValueError):
                t4_full_analyze.summarize(ref | {cores[0]: bad}, scores)

    def test_full_design_reads_every_file(self) -> None:
        import contextlib
        import gzip
        import io
        import tempfile
        from unittest import mock

        def rows(values):
            return "core\tstatistic\trank\tvalue\n" + "".join(f"{i},{j}\tsnr\t1\t{v}\n" for (i, j), v in values.items())

        cores = t4_full_analyze.CORES
        with tempfile.TemporaryDirectory() as name:
            stage2, evidence = Path(name, "stage2"), Path(name, "evidence")
            evidence.mkdir()
            with gzip.open(evidence / "peaks-reverse.tsv.gz", "wt") as h:
                h.write(rows({c: 100.0 + n for n, c in enumerate(cores)}))
            # Core n scores below its own reference under unit m when bit m of n is set (cd) or clear (cds).
            for family, bit in (("cd", 1), ("cds", 0)):
                for m, u in enumerate(t4_full_analyze.UNITS):
                    folder = stage2 / f"search3-V4-{family}{u}"
                    folder.mkdir(parents=True)
                    for n, c in enumerate(cores):
                        value = 100.0 + n + (-0.5 if n >> m & 1 == bit else 0.5)
                        (folder / f"core-{c[0]}-{c[1]}.tsv").write_text(rows({c: value}))
            expected = {u: sum(n >> m & 1 for n in range(56)) for m, u in enumerate(t4_full_analyze.UNITS)}
            argv = ["t4_full_analyze.py", str(stage2), str(evidence)]
            with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
                out = t4_full_analyze.main()
                self.assertEqual(out["cd"]["per_unit"], {u: k / 56 for u, k in expected.items()})
                self.assertEqual(out["cds"]["per_unit"], {u: 1 - k / 56 for u, k in expected.items()})
                ranks = [n.bit_count() for n in (i % 16 for i in range(56))]
                self.assertEqual(out["cd"]["histogram"], [ranks.count(k) for k in range(5)])
                for missing in ("search3-V4-cd37/core-3-4.tsv", "search3-V4-cds121/core-7-6.tsv"):
                    path = stage2 / missing
                    held = path.read_text()
                    path.unlink()
                    with self.assertRaises(FileNotFoundError):
                        t4_full_analyze.main()
                    path.write_text(held)

    def test_mode_names(self) -> None:
        self.assertTrue(ccd.CD_MODE.match("cd1") and ccd.CD_MODE.match("cds127"))
        self.assertIsNone(ccd.CD_MODE.match("cd0"))
        self.assertIsNone(ccd.CD_MODE.match("cdx5"))
        with self.assertRaises(SystemExit):
            ccd.cd_shuffle(140, 256, signed=False)
        for p in (128, 200, 255):
            with self.assertRaises(SystemExit):
                ccd.cd_shuffle(140, p, signed=True)
        self.assertEqual(int((ccd.cd_shuffle(140, 127, signed=True)[0] >= 0).sum()), 128)


if __name__ == "__main__":
    unittest.main()
