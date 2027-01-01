# Quantum Inspire submit lease: one logical batch

Review against main `61c0608d7`, January 1, 2027. Tier T3: provider
admission and execution concurrency.

## Reproductions and dispositions

- A grant with known nonce and a duration of 10^400 raised OverflowError
  before releasing it, and 3,601 or 10^100 seconds could extend the
  client-side deadline. The lease uses the supported broker client's
  upper bound of 3,600 seconds and the existing lower margin bound,
  without a float conversion until the range is established. Invalid
  durations return the known nonce before refusal.
- A second logical batch POST was dispatched under the same lease,
  including after the first request lost its answer. The batch-status
  callback could then refer to the wrong batch at release time. The
  leased client now refuses any second logical batch creation once a
  creation has been dispatched. An authenticated transport resend of
  the same logical request remains allowed within its existing deadline;
  both this and the unknown-answer retention are tested.
- Non-integer or nonpositive batch creation IDs could install the status
  callback, and the Boolean True in an id-filtered read matched integer
  ID 1. An invalid creation ID now leaves a dispatched creation
  unresolved; a fresh read must name that exact integer ID.
- A non-Boolean hardware flag or a mismatched backend type ID could
  classify a hardware batch as an emulator. A missing flag raised a
  KeyError. The lease reads an
  exact integer backend type identity and Boolean hardware flag before
  allowing the provider route. No write follows an invalid classification.

## Evidence and boundaries

The first eight new controls gave five failures on main, the malformed
creation-ID controls gave five failures, the fresh Boolean-ID control
gave one, the malformed hardware-flag controls gave five, and the
backend-ID controls gave three. The authenticated resend and refusal of
NaN/infinity were pre-existing positive controls. After the fix:

    "$PYTHON" -B -m pytest -q tests/scripts/test_qi_platform_leased.py tests/scripts/test_qi_series_submit_lease.py tests/scripts/test_qi_platform_wave_policy.py tests/scripts/test_qi_pathion_coset_series_lock.py tests/scripts/test_qi_tuna_bounded_lock.py

148 tests pass in the pinned Python 3.14.7 environment. Pinned Ruff format,
Ruff check and mypy pass on the three touched Python files. All HTTP and
lease commands in the touched tests are stand-ins. No provider job,
credentials or broker configuration changed.

The lease remains client-side and the provider does not accept a fencing
token: an OS suspension between check and dispatch, a request exceeding
the safety margin, an inconsistent service read, and nonleased clients
are still explicitly outside this guarantee. See the live guide
[Submit lease](../../../notes/quantum_inspire/usage.md#submit-lease).


## Independent local review follow-up

On the reviewed head `fa5e2c18b`, a stand-in returned the correct
backend ID 7 with false on the admission read and true on the submit
route's subsequent read. It reached batch POST without a lease.
The opposite flip also reached the write; both controls failed.
The first classification now binds the submit-lease session, and
the shared client rejects mismatches or malformed identity/flag
on later reads of the same type. A third control catches the
identity refusal and tries to write again; that too was dispatched
before the invalidation latch. It now remains refused. These
checks do not assert the server's classification is correct,
only that the route will not write after contradictory reads.
No provider job or real broker call tested the change.
