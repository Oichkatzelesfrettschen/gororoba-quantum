"""The exact checks behind the point-table section of the archive note each pass and return their stated values."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import chatgpt_archive_lattice_checks as claims


def test_every_check_passes_with_its_values() -> None:
    record = cast("dict[str, Any]", claims.all_checks())
    if record["generating_rule"] != {"ternary": 6561, "even_sum": 3281, "first_coordinate_not_1": 2187, "controls": 4}:
        raise AssertionError(f"generating rule {record['generating_rule']}")
    norms = record["roots_in_tables"]
    if [norms[n].get("2", 0) for n in ("32", "256", "512", "1024", "2048", "3281")] != [0, 1, 3, 14, 97, 112]:
        raise AssertionError(f"roots {norms}")
    if norms["32"] != {"4": 1, "6": 19, "8": 12}:
        raise AssertionError(f"squared norms of the 32-row table {norms['32']}")
    if record["table_symmetries"] != {"32": 192, "256": 24, "512": 4, "1024": 4, "2048": 8}:
        raise AssertionError(f"symmetries {record['table_symmetries']}")
    if record["half_integer_octonions"] != {
        "norm_1": 16,
        "norm_2": 368,
        "even_sum_norm_2": 240,
        "larger_closed_sets": 7,
    }:
        raise AssertionError(f"half-integer octonions {record['half_integer_octonions']}")
    if record["doubling_rules"]["a d + b c*"] != {"2": True, "4": False, "8": False}:
        raise AssertionError(f"doubling rules {record['doubling_rules']}")
    if record["label_order"] != {"32": 16, "256": 128, "512": 256, "1024": 512, "2048": 1024}:
        raise AssertionError(f"labels {record['label_order']}")
    if record["zero_product_graphs"] != {
        "edges": {"16": 84, "32": 924, "64": 7980},
        "empty_cells": {
            "16": [0] * 7,
            "32": [0] * 8 + [96] * 7,
            "64": [0] * 8 + [384] * 7 + [0] + [672] * 8 + [288] * 7,
        },
    }:
        raise AssertionError(f"zero-product graphs {record['zero_product_graphs']}")


def test_the_edge_rule_reads_the_product() -> None:
    signs = [[claims.cd_sign(16, x, y) for y in range(16)] for x in range(16)]
    if claims.zero_types(signs, 1, 2, 4, 7) != [-1] or claims.zero_types(signs, 1, 2, 7, 4) != [1]:
        raise AssertionError("(e_1 + e_10)(e_4 - e_15) = 0 and (e_1 + e_10)(e_7 + e_12) = 0 are the zero products")
    if claims.zero_types(signs, 1, 2, 2, 1) or claims.zero_types(signs, 1, 2, 1, 2):
        raise AssertionError("a vertex meets itself or its exchange")
    signs[10][15] *= -1
    if claims.zero_types(signs, 1, 2, 4, 7):
        raise AssertionError("a flipped sign leaves the zero product")


def test_controls_reject_wrong_statements() -> None:
    chain = [tuple(int(i <= k) for i in range(8)) for k in range(8)]
    if claims.symmetries(chain) != 1 or claims.symmetries(chain[:7]) != 2:
        raise AssertionError("a chain has no symmetry but the sign of a coordinate it leaves at 0")
    if claims.symmetries(chain + [tuple(-x for x in v) for v in chain]) != 2:
        raise AssertionError("a chain with its negatives has the identity and the negation")
    if claims.is_table([*claims.even_sum(claims.ternary())[1:32], (-1,) * 8]):
        raise AssertionError("a table with its first row moved to the end passes")
    refused = (
        lambda: claims.symmetries([(3, 0, 0, 0, 0, 0, 0, 0)]),
        lambda: claims.symmetries([]),
        lambda: claims.symmetries([chain[0], chain[0]]),
        lambda: claims.closed([256]),
        lambda: claims.multiply("a d", (1,), (1,)),
        lambda: claims.multiply("a* d + c b", (1, 0, 0), (0, 1, 0)),
        lambda: claims.is_table(chain),
        lambda: claims.are_labels([[0]]),
        lambda: claims.two_term_graph(8),
        lambda: claims.two_term_graph(48),
    )
    for call in refused:
        try:
            call()
        except AssertionError:
            continue
        raise AssertionError("an input outside the domain of a check passes")
    if claims.closed([0b00000011]) or not claims.closed([0b11111111]):
        raise AssertionError("closure accepts (e_0 + e_1)/2 or rejects (e_0 + ... + e_7)/2")
