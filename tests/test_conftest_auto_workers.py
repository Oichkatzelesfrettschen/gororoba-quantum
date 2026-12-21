"""The -n auto pool size of tests/conftest.py."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest import mock

_SPEC = importlib.util.spec_from_file_location("conftest_under_test", Path(__file__).with_name("conftest.py"))
if _SPEC is None or _SPEC.loader is None:
    raise ImportError("tests/conftest.py is not loadable")
conftest = importlib.util.module_from_spec(_SPEC)
# conftest.py inserts three sys.path entries at module scope; a second execution keeps them out of this process.
_PATH = list(sys.path)
try:
    _SPEC.loader.exec_module(conftest)
finally:
    sys.path[:] = _PATH


class AutoWorkersTest(unittest.TestCase):
    def test_a_large_host_runs_at_most_the_cap(self) -> None:
        with mock.patch.object(conftest.parallel, "workers", return_value=32):
            self.assertEqual(conftest.pytest_xdist_auto_num_workers(mock.Mock()), conftest.AUTO_WORKER_CAP)
        self.assertEqual(conftest.AUTO_WORKER_CAP, 8)

    def test_a_small_host_keeps_its_own_bound(self) -> None:
        with mock.patch.object(conftest.parallel, "workers", return_value=3):
            self.assertEqual(conftest.pytest_xdist_auto_num_workers(mock.Mock()), 3)


if __name__ == "__main__":
    unittest.main()
