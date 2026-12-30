"""The hook of tests/conftest.py that fails a test which changes a resource limit of its process."""

from __future__ import annotations

import resource
from pathlib import Path
from typing import Any

import pytest

CONFTEST = Path(__file__).with_name("conftest.py")


@pytest.fixture
def guard(request: pytest.FixtureRequest) -> Any:
    """The hook around this test's own item, advanced to the point where the test would run."""
    plugins = request.config.pluginmanager.get_plugins()
    (conftest,) = [plugin for plugin in plugins if getattr(plugin, "__file__", None) == str(CONFTEST)]
    hook = conftest.pytest_runtest_call(request.node)
    next(hook)
    return hook


def test_a_test_that_keeps_its_limits_passes(guard: Any) -> None:
    with pytest.raises(StopIteration):
        guard.send(None)


@pytest.mark.parametrize("failure", (None, ValueError("the test's own failure")))
def test_a_changed_limit_fails_the_test_that_changed_it(guard: Any, failure: ValueError | None) -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    resource.setrlimit(resource.RLIMIT_NOFILE, (soft - 1, hard))
    try:
        with pytest.raises(AssertionError, match="RLIMIT_NOFILE") as caught:
            guard.send(None) if failure is None else guard.throw(failure)
    finally:
        resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))
    if caught.value.__context__ is not failure:
        raise AssertionError(f"the guard hides the failure of the test: {caught.value.__context__!r}")
