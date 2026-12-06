"""Four trivial tests under one xdist_group, scheduled by tests/ci/test_loadgroup_node_ids.py."""

import pytest

pytestmark = pytest.mark.xdist_group("loadgroup_probe")


@pytest.mark.parametrize("case", range(4))
def test_member(case: int) -> None:
    if case not in range(4):
        pytest.fail(f"unexpected case {case}")
