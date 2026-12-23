"""Bounded hybrid Shor host and order-finding surface.

Scope: a demonstration at N = 15, a = 2, and a negative result.
docs/design/factoring/notes.md derives why no product of Cayley-Dickson basis
left multiplications is a modular multiplier at any dimension, against the
published RSA-2048 resource floor of arXiv:2505.15917. No module here holds key
material, a protocol or an attack: the host stages are exact arithmetic over a
modulus below 2^64, and the circuits are order finding on a textbook case.

core carries the exact host stages, order_finding the semiclassical circuit
surface, and hybrid_shor the credential-free CLI. The names re-exported below
keep a sibling module importing from factoring as it did before the move.
"""

from __future__ import annotations

from factoring.core import (
    MultiplierResource,
    OrderCandidate,
    OrderFindingPlan,
    PhaseRecovery,
    PrecheckResult,
    classical_precheck,
    decode_counts,
    distribution_success,
    ideal_phase_distribution,
    make_order_finding_plan,
    reference_multiplicative_order,
)

__all__ = [
    "MultiplierResource",
    "OrderCandidate",
    "OrderFindingPlan",
    "PhaseRecovery",
    "PrecheckResult",
    "classical_precheck",
    "decode_counts",
    "distribution_success",
    "ideal_phase_distribution",
    "make_order_finding_plan",
    "reference_multiplicative_order",
]
