"""Bounded hybrid Shor host and order-finding surface.

Scope: a bounded demonstration and a negative result. The executable frontier is
N = 15 with a = 2; the N = 21 cases stand at compile-only status, checked in
ideal simulation. docs/design/factoring/notes.md derives why no product of
Cayley-Dickson basis left multiplications is a modular multiplier at any
dimension, against the RSA-2048 resource estimate of arXiv:2505.15917, the cost
of one construction rather than a proven lower bound. No module here holds key
material, a protocol or an attack: the host stages are exact arithmetic over a
modulus below 2^64, and the circuits are order finding on N = 15 and N = 21.

core carries the exact host stages, order_finding the semiclassical circuit
surface, and hybrid_shor the credential-free CLI. The names re-exported below
keep a sibling module importing from factoring as it did before the move.
"""

from __future__ import annotations

from factoring.core import (
    MAX_EXACT_PRECHECK_MODULUS,
    MultiplierResource,
    OrderCandidate,
    OrderFindingPlan,
    PhaseRecovery,
    PrecheckResult,
    classical_precheck,
    continued_fraction_convergents,
    decode_counts,
    distribution_success,
    extract_factors,
    ideal_phase_distribution,
    is_prime,
    make_order_finding_plan,
    parse_count_key,
    perfect_power,
    recover_from_measurement,
    reference_multiplicative_order,
    shots_for_success,
    validate_order_multiple,
)

__all__ = [
    "MAX_EXACT_PRECHECK_MODULUS",
    "MultiplierResource",
    "OrderCandidate",
    "OrderFindingPlan",
    "PhaseRecovery",
    "PrecheckResult",
    "classical_precheck",
    "continued_fraction_convergents",
    "decode_counts",
    "distribution_success",
    "extract_factors",
    "ideal_phase_distribution",
    "is_prime",
    "make_order_finding_plan",
    "parse_count_key",
    "perfect_power",
    "recover_from_measurement",
    "reference_multiplicative_order",
    "shots_for_success",
    "validate_order_multiple",
]
