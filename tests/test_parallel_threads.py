"""The thread map keeps item order and its thread bound under the process budget."""

from __future__ import annotations

import unittest
from unittest import mock

import parallel
import parallel_threads


def _fail_on_three(item: int) -> int:
    if item == 3:
        raise ValueError(item)
    return item


class ThreadMapTest(unittest.TestCase):
    def test_the_self_test_passes(self) -> None:
        with mock.patch.object(parallel, "workers", lambda: 4):
            self.assertTrue(parallel_threads.self_test().startswith("parallel_threads: order kept"))

    def test_a_budget_of_one_runs_in_the_caller_thread(self) -> None:
        with mock.patch.object(parallel, "workers", lambda: 1):
            idents = set(parallel_threads.ordered_thread_map(parallel_threads._thread_ident, list(range(16)), 8))
        self.assertEqual(len(idents), 1)

    def test_the_first_exception_propagates(self) -> None:
        with mock.patch.object(parallel, "workers", lambda: 4), self.assertRaises(ValueError) as caught:
            parallel_threads.ordered_thread_map(_fail_on_three, list(range(8)))
        self.assertEqual(caught.exception.args, (3,))


if __name__ == "__main__":
    unittest.main()
