"""ci/shard_tests.py partitions the test files, balances them by time and refuses a malformed shard."""

from __future__ import annotations

import pytest
import shard_tests


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


@pytest.mark.parametrize("count", [1, 3, 7])
def test_shards_partition_the_files(count: int) -> None:
    files = [f"tests/test_{i}.py" for i in range(20)]
    parts = shard_tests.shards(files, {"tests/test_3.py": 9.0}, count)
    require(len(parts) == count)
    require(sorted(f for part in parts for f in part) == sorted(files))


def test_the_longest_file_leaves_the_rest_to_the_other_shard() -> None:
    parts = shard_tests.shards(["a", "b", "c"], {"a": 5.0, "b": 2.0, "c": 2.0}, 2)
    require(parts == [["a"], ["b", "c"]])


@pytest.mark.parametrize("argument", ["", "0/3", "4/3", "1", "a/b", "1/0"])
def test_a_malformed_shard_is_refused(argument: str) -> None:
    require(shard_tests.main([argument]) == 2)


def test_the_printed_shards_cover_the_tree(capsys: pytest.CaptureFixture[str]) -> None:
    seen: list[str] = []
    for k in (1, 2, 3):
        require(shard_tests.main([f"{k}/3"]) == 0)
        seen += capsys.readouterr().out.split()
    expected = {p.relative_to(shard_tests.ROOT).as_posix() for p in (shard_tests.ROOT / "tests").rglob("test_*.py")}
    require(len(seen) == len(set(seen)))
    require(set(seen) == expected - {shard_tests.CONTRACTS})
