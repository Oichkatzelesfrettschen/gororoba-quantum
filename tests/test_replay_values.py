"""A tolerant numerical replay preserves exact typed fields and rejects nonfinite estimates."""

# ruff: noqa: S101

import pytest

from replay_values import require_replay


def test_replay_retains_shape_and_exact_types() -> None:
    reference = {"count": 1, "estimate": 0.5, "flag": True, "levels": [2, 3]}
    require_replay(reference, reference, float_tolerance=1e-6)
    for changed in (
        {key: value for key, value in reference.items() if key != "count"},
        reference | {"extra": 0},
        {key if key != "count" else "renamed": value for key, value in reference.items()},
    ):
        with pytest.raises(ValueError, match=r"\$"):
            require_replay(changed, reference, float_tolerance=1e-6)

    for key, value in (
        ("count", 1.0),
        ("count", True),
        ("flag", 1),
        ("levels", [2]),
        ("estimate", float("nan")),
        ("estimate", float("inf")),
        ("estimate", 0.6),
    ):
        with pytest.raises(ValueError, match=key):
            require_replay(reference | {key: value}, reference, float_tolerance=1e-6)


def test_replay_checks_absolute_and_relative_bounds() -> None:
    require_replay(5e-7, 0.0, float_tolerance=1e-6)
    require_replay(1e6 + 0.5, 1e6, float_tolerance=1e-6)
    with pytest.raises(ValueError, match=r"\$"):
        require_replay(2e-6, 0.0, float_tolerance=1e-6)
    with pytest.raises(ValueError, match=r"\$"):
        require_replay(1e6 + 2.0, 1e6, float_tolerance=1e-6)
    with pytest.raises(ValueError, match=r"\$"):
        require_replay(float("inf"), float("inf"), float_tolerance=1e-6)


@pytest.mark.parametrize("observed", [{}, {"x": 1, "y": 2}, {"renamed": 1}])
def test_replay_rejects_changed_key_sets(observed: dict[str, int]) -> None:
    with pytest.raises(ValueError, match=r"differs at \$$"):
        require_replay(observed, {"x": 1}, float_tolerance=1e-6)


@pytest.mark.parametrize(
    ("observed", "expected"),
    [(float("inf"), float("inf")), (True, 1), (0.000005, 0.0), (1000003.0, 1000000.0)],
)
def test_replay_rejects_values_outside_the_contract(observed: object, expected: object) -> None:
    with pytest.raises(ValueError, match=r"differs at \$\.value"):
        require_replay({"value": observed}, {"value": expected}, float_tolerance=1e-6)


def test_replay_admits_relative_and_absolute_tolerances() -> None:
    require_replay(0.0000005, 0.0, float_tolerance=1e-6)
    require_replay(1000000.5, 1000000.0, float_tolerance=1e-6)


@pytest.mark.parametrize("tolerance", [float("inf"), float("nan"), -1e-6])
def test_replay_refuses_invalid_tolerance(tolerance: float) -> None:
    with pytest.raises(ValueError, match="finite and nonnegative"):
        require_replay(2, 2, float_tolerance=tolerance)
