"""Grover depth-law family: ideal laws, member order, depth statistic and counting estimate."""

import pytest

import grover4_depth as g
from gram_decoder import require


def test_self_test_passes() -> None:
    g.self_test()


def test_order_is_mirrored_and_starts_deep() -> None:
    cells = g.order()
    half = len(cells) // 2
    require(cells[:half] == cells[half:][::-1], "mirrored order")
    require(cells[0][0] == "search" and cells[0][2] == max(g.DEPTHS), "deepest search circuit first")


def test_marks_complement_bitwise() -> None:
    a, b = g.MARKS
    require(all(x != y for x, y in zip(a, b, strict=True)), "complementary marks")


@pytest.mark.parametrize("drop", [0.03, 0.08])
def test_depth_statistic_sees_a_third_iteration_kink(drop: float) -> None:
    p = {k: g.UNIFORM + 0.9 * 0.93**k * (g.ideal_marked(k) - g.UNIFORM) for k in (1, 2, 3)}
    n = dict.fromkeys((1, 2, 3), 10**6)
    require(abs(g.depth_statistic(p, n)["f"]) < 1e-12, "geometric retention gives f = 0")
    p[3] -= drop
    stat = g.depth_statistic(p, n)
    require(abs(stat["f"] + drop / (g.ideal_marked(3) - g.UNIFORM)) < 1e-9, "f moves by the third-depth loss")
    require(stat["f"] / stat["se"] < -3, "the kink resolves at a million shots")


def test_counting_estimate_recovers_theta_and_moves_under_loss() -> None:
    exact = {k: g.ideal_marked(k) for k in g.DEPTHS}
    n = dict.fromkeys(g.DEPTHS, 10**5)
    require(abs(g.counting_estimate(exact, n)["bias"]) < 1e-4, "noiseless counting")
    damped = {k: g.UNIFORM + 0.8**k * (v - g.UNIFORM) for k, v in exact.items()}
    require(abs(g.counting_estimate(damped, n)["bias"]) > 1e-2, "loss biases the estimate")
