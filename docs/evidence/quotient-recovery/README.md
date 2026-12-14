# Quotient and observation recovery controls

2026-12-14; CPU only. No QPU jobs or external metered simulations.
See [proof and scope](../../notes/topics/quotient-recovery.md) and
[prior art](../../notes/topics/quotient-recovery-prior-art.md).

The report was generated under CPython 3.14.7:
```sh
PYTHONPATH=gororoba_quantum python -m quotient_recovery --bits 4 > docs/evidence/quotient-recovery/precision-profile.json
PYTHONPATH=gororoba_quantum python -m pytest -q tests/test_quotient_recovery.py tests/test_gram_recovery.py
ruff check gororoba_quantum/quotient_recovery.py tests/test_quotient_recovery.py
mypy gororoba_quantum/quotient_recovery.py tests/test_quotient_recovery.py
```

27 tests passed (4.43 s); Ruff and mypy passed for the two changed Python
files. The census independently compares the predicted dimension-16
rank with exact XOR row elimination for every binary vector. Signed
controls use the canonical integral CD action. SHA-256:
```text
d51f0bd16fcdd64a42b0bae6d3370362404889db85ff342ab8969a9ab192ad23  precision-profile.json
75688bec3c2af28269b6e51b017ccbfb48bc59ba86d95c7ad9990deac62dfb9b  gororoba_quantum/quotient_recovery.py
fbb84796222b169946a2f35ac98b2199e4301cabced72854346ed035c76ef1ad  tests/test_quotient_recovery.py
```

Formal counterpart: [math PR #308](https://github.com/Oichkatzelesfrettschen/gororoba-math/pull/308),
source commit 5bc24b642bbea36c63c10217b3adb87d405acfed, module
ObservationRecovery. SHA-256 of source:
3eb3409f0a69fe2c29b95e3c8bc8b7c1abeba597d7d82547ae8e32fd10a78216.
Targeted Lean build with warnings as failures passed (740 jobs);
axiom audit 18 declarations, 0 outside the allow list;
kernel replay passed. This is not a complete repository CI receipt or
a formal proof of the Python matrix algorithm.
