"""Tests of the sampled pattern-class census: the Horvitz-Thompson class-size estimator and its bound."""

from __future__ import annotations

import sys
import unittest
import unittest.mock
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(1, str(ROOT / "gororoba_quantum"))

import blind_s19_ccd3_pattern_census as pc  # noqa: E402

import qrng_seeds  # noqa: E402

SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T045805Z.json#6"
PARITY_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T045805Z.json#15"
IDLE_SEED = "qrng:docs/evidence/anu_qrng/draw-2026-12-23T065801Z.json#6"


def pytest_importorskip(name):
    try:
        return __import__(name)
    except ImportError as exc:
        raise unittest.SkipTest(f"{name} is not installed") from exc


def family(sizes):
    sizes = np.asarray(sizes)
    return np.repeat(np.arange(len(sizes)), sizes), float((sizes**2).sum() / sizes.sum())


class SampleSlabTest(unittest.TestCase):
    def test_generators_that_are_not_finite_are_refused(self):
        pytest_importorskip("torch")
        sky = SimpleNamespace(track=lambda frame, P, device: np.zeros((1, 2, 2)))
        space = SimpleNamespace(strips={59: ("a",), 73: ("b",)})
        world = SimpleNamespace(frame=None, sky19=sky, space=space, skies={"a": None, "b": None})
        with (
            unittest.mock.patch.object(pc.cs, "reference_params", return_value=None),
            unittest.mock.patch.object(pc.cs, "generators", return_value=(np.full((2, 2), np.nan), None, None)),
            self.assertRaisesRegex(ValueError, "generators are not finite"),
        ):
            pc.sample_slab(world, 0, 1e-5, None, None, 10, print, 1e9)


class ClassMomentsTest(unittest.TestCase):
    def test_full_sample_gives_the_exact_class_moments(self):
        classes, k_w = family([1, 1, 2, 3, 7])
        m = pc.class_moments(classes, np.ones(len(classes)))
        self.assertAlmostEqual(m["k_w"], k_w)
        self.assertEqual((m["n"], m["classes"], m["largest"], m["colliding"], m["pairs"]), (14, 5, 7, 3, 1 + 3 + 21))
        self.assertAlmostEqual(m["pairs_hat"], 2 + 6 + 42)

    def test_order_and_labels_do_not_change_the_estimate(self):
        classes, _ = family([4, 1, 9, 2])
        w = np.linspace(1.0, 3.0, len(classes))
        perm = np.arange(len(classes))[::-1]
        a = pc.class_moments(classes, w)
        b = pc.class_moments(classes[perm] * 7 + 3, w[perm])
        self.assertAlmostEqual(a["k_w"], b["k_w"])
        self.assertAlmostEqual(a["n_hat"], b["n_hat"])

    def test_bernoulli_sample_recovers_k_w_within_its_interval(self):
        rng = np.random.default_rng(qrng_seeds.resolve(SEED, ROOT)[0])
        for sizes in ([1] * 20000, [400] * 50 + [1] * 20000):
            classes, k_w = family(sizes)
            p = 0.2
            keep = rng.random(len(classes)) < p
            w = np.full(int(keep.sum()), 1.0 / p)
            m = pc.class_moments(classes[keep], w)
            lo, mid, hi = pc.bootstrap_k_w(classes[keep], w, rng, 200)
            if m["colliding"] == 0:
                self.assertEqual((lo, mid, hi), (1.0, 1.0, None))
                continue
            self.assertTrue(lo <= mid <= hi)
            self.assertTrue(lo <= k_w <= hi, (lo, k_w, hi))
            self.assertLess(abs(m["k_w"] / k_w - 1.0), 0.15)

    def test_a_sample_without_pairs_has_no_upper_bound(self):
        """Five singleton classes at weight 1,000 give no pair term; the bootstrap draws nothing and stays open."""
        idle = np.random.default_rng(qrng_seeds.resolve(IDLE_SEED, ROOT)[0])
        self.assertEqual(pc.bootstrap_k_w(np.arange(5), np.full(5, 1000.0), idle, 20), [1.0, 1.0, None])
        self.assertEqual(pc.bootstrap_terms(np.zeros(0), 5000.0, idle, 20), [1.0, 1.0, None])

    def test_a_non_finite_prefilter_model_is_refused(self):
        offset, response = np.zeros(4), np.ones((6, 4))
        pc.require_finite_model(3, offset, response)
        for bad in (np.array([0.0, np.nan, 0.0, 0.0]), np.array([np.inf, 0.0, 0.0, 0.0])):
            with self.assertRaises(SystemExit):
                pc.require_finite_model(6, bad, response)
        with self.assertRaises(SystemExit):
            pc.require_finite_model(6, offset, np.full((6, 4), np.nan))

    def test_a_merged_hash_moves_the_estimate(self):
        """Mutant: a hash that ignores the pattern merges every class into one and must not read as the true K_w."""
        classes, k_w = family([1] * 2000)
        merged = pc.class_moments(np.zeros(len(classes), np.int64), np.ones(len(classes)))
        self.assertAlmostEqual(merged["k_w"], len(classes))
        self.assertGreater(merged["k_w"], 100 * k_w)

    def test_invalid_samples_fail(self):
        for classes, weights in (
            (np.zeros(0, np.int64), np.zeros(0)),
            (np.zeros(3, np.int64), np.array([1.0, 0.5, 1.0])),
            (np.zeros(3, np.int64), np.ones(2)),
        ):
            with self.assertRaises(ValueError):
                pc.class_moments(classes, weights)

    def test_sorted_member_matches_isin(self):
        sorted_keys = np.array([2, 5, 9, 40, 41])
        keys = np.array([0, 2, 6, 41, 99, 9])
        np.testing.assert_array_equal(pc.sorted_member(sorted_keys, keys), np.isin(keys, sorted_keys))
        self.assertFalse(pc.sorted_member(np.zeros(0, np.int64), keys).any())

    def test_device_moments_match_the_host_moments(self):
        torch = pytest_importorskip("torch")
        classes, _ = family([1, 1, 2, 3, 7, 1, 40])
        w = np.linspace(1.0, 4.0, len(classes))
        host = pc.class_moments(classes * 13 + 5, w)
        dev, per = pc.device_class_moments(torch.as_tensor(classes * 13 + 5), torch.as_tensor(w))
        for k, v in host.items():
            self.assertAlmostEqual(dev[k], v, places=9, msg=k)
        seed = qrng_seeds.resolve(PARITY_SEED, ROOT)[0]
        a = pc.bootstrap_k_w(classes * 13 + 5, w, np.random.default_rng(seed), 50)
        b = pc.bootstrap_terms(per, dev["n_hat"], np.random.default_rng(seed), 50)
        np.testing.assert_allclose(a, b, rtol=1e-12)

    def test_speedup_bound_is_the_jensen_bound_of_the_class_mix(self):
        k_star = 90.0
        sizes = np.array([1, 1, 5, 400, 3000])
        exact = sizes.sum() / np.minimum(sizes, k_star).sum()
        k_w = float((sizes**2).sum() / sizes.sum())
        self.assertLessEqual(exact, pc.speedup_bound(k_w, k_star))
        self.assertAlmostEqual(pc.speedup_bound(1.0, k_star), 91.0 / 90.0)


if __name__ == "__main__":
    unittest.main()
