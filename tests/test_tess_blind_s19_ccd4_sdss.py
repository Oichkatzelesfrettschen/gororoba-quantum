"""The SDSS reading and the all-image orbit fit of the CCD 4 body, on made-up images."""

import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "tess-tglc-star-model"


def require(condition):
    if not condition:
        raise AssertionError


@pytest.fixture(scope="module")
def codes():
    """Keep the astronomy package separate from the repository's rebound.py helper."""
    pytest.importorskip("astropy")
    pytest.importorskip("scipy")
    path = list(sys.path)
    helper = HERE.parents[2] / "gororoba_quantum"
    chain = {"blind_s19_ccd4_joint_orbit", "blind_s19_ccd4_sdss", "human_made", "second_fit"}

    def detach():
        names = [n for n in sys.modules.copy() if n in chain or n == "rebound" or n.startswith("rebound.")]
        return {n: sys.modules.pop(n) for n in names}

    before = detach()
    try:
        sys.path[:] = [str(HERE), *(p for p in path if Path(p).resolve() != helper)]
        if callable(getattr(before.get("rebound"), "Simulation", None)):
            sys.modules.update({n: m for n, m in before.items() if n not in chain})
        try:
            engine = importlib.import_module("rebound")
        except ModuleNotFoundError as exc:
            if exc.name != "rebound":
                raise
            # Image scoring only reads human_made.fit at import. Leave integration unavailable.
            sys.modules["human_made"] = SimpleNamespace(fit=None)
            engine = None
        joint = importlib.import_module("blind_s19_ccd4_joint_orbit")
        if engine is None:
            require(joint.d.h is sys.modules["human_made"] and joint.d.h.fit is None and joint.fit is None)
        else:
            require(joint.fit.rebound is engine and callable(getattr(engine, "Simulation", None)))
        yield joint.d, joint
    finally:
        sys.path[:] = path
        detach()
        sys.modules.update(before)


def test_joint_orbit_integrates_a_massless_body(codes):
    _, joint = codes
    if joint.fit is None:
        pytest.skip("astronomy REBOUND is unavailable")
    sim = joint.fit.system([40.0, 0.0, 0.0, 0.0, 0.0027, 0.0])
    sim.integrate(1.0)
    require(sim.N == 6 and sim.N_active == 5)
    require(39.9 < sim.particles[5].x < 40.1)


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
