"""The SDSS reading and the all-image orbit fit of the CCD 4 body, on made-up images."""

import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"


def require(condition):
    if not condition:
        raise AssertionError


@pytest.fixture(scope="module")
def codes():
    """The two scripts; gororoba_quantum holds a module named rebound too, so the package's name is freed again."""
    before = sys.modules.pop("rebound", None)
    path = list(sys.path)
    sys.path.insert(0, str(HERE))
    try:
        joint = pytest.importorskip("blind_s19_ccd4_joint_orbit", exc_type=ImportError)
        yield joint.d, joint
    finally:
        sys.path[:] = path
        sys.modules.pop("rebound", None)
        if before is not None:
            sys.modules["rebound"] = before


def scene(shape=(300, 60), noise=1.0):
    axis = np.arange(-8, 9)
    psf = np.exp(-(axis**2 + axis[:, None] ** 2) / 2 / 1.5**2)
    value = np.zeros(shape)
    return value, np.ones(shape, bool), psf / psf.sum(), 60.0, noise, None, 1.5


def test_a_planted_body_reads_its_expected_s_and_an_empty_place_zero(codes):
    d, _ = codes
    held = scene()
    track = np.array([[4.0, 150.0], [4.5, 150.0]])
    s, _, share = d.score([d.layers(held, [(4.0, 150.0)])], [track], 0.0)
    psf = held[2]
    require(share == 1.0)
    require(0.9 < s / (60.0 * np.sqrt((psf**2).sum())) < 1.01)
    require(d.score([d.layers(held)], [track], 0.0)[0] == pytest.approx(0.0, abs=1e-6))


def test_a_place_off_the_frame_is_unseen(codes):
    d, _ = codes
    s, _, share = d.score([d.layers(scene(), [(4.0, 150.0)])], [np.array([[-30.0, 150.0]])], 0.0)
    require(s == -np.inf)
    require(share == 0.0)


def test_joint_fit_recovers_a_shift_shared_by_all_images(codes):
    _, joint = codes
    dy, dx = np.meshgrid(joint.TICKS, joint.TICKS, indexing="ij")
    change = np.zeros((40, 2, 6))
    change[:, 0, 0] = np.linspace(-1, 1, 40)
    change[:, 1, 1] = np.linspace(-1, 1, 40)
    truth = np.array([0.8, -0.6, 0, 0, 0, 0])
    middle = change @ truth
    top = np.exp(-((dx - middle[:, 0, None, None]) ** 2 + (dy - middle[:, 1, None, None]) ** 2) / 2)
    images = joint.Images({"change": change, "top": top, "weight": np.ones_like(top)}, np.ones(40, bool))
    found = joint.minimize(images.cost, np.zeros(6), method="Powell")
    require(found.x[:2] == pytest.approx(truth[:2], abs=0.02))
    require(images.cost(truth) == pytest.approx(-(40.0**2) / 40 / 2, rel=5e-3))


def test_an_orbit_that_pushes_an_image_off_its_stamp_is_refused(codes):
    _, joint = codes
    ticks = len(joint.TICKS)
    change = np.zeros((2, 2, 6))
    change[1, 0, 0] = 1.0
    top = np.stack([np.full((ticks, ticks), 10.0), np.full((ticks, ticks), -10.0)])
    images = joint.Images({"change": change, "top": top, "weight": np.ones_like(top)}, np.ones(2, bool))
    require(images.cost(np.zeros(6)) == pytest.approx(0.0, abs=1e-9))
    require(images.cost(np.array([4.0, 0, 0, 0, 0, 0])) == pytest.approx(0.0, abs=1e-9))
    # Dropping the image that disagrees would lower the cost to -50.
    require(images.cost(np.array([6.0, 0, 0, 0, 0, 0])) == joint.REFUSED)
