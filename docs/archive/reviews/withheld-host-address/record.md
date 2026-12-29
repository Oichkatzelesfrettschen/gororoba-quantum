# Withholding a host address in the Tuna readout records

Tier T2. The owner ruled that the resolved IPv4 address of a public
monitoring endpoint leaves every tracked file. Nine files held it: one
note, one archived review and seven records of
`docs/evidence/tuna-projector-geometry`. Each occurrence now reads
`address-withheld`.

## Route

The nine files are cited by sha256 in five verification or review
records and in receipts of two open plan records. A first form of the
change moved those 38 citations to the new bytes;
`scripts/plan_tracker.py check --base origin/main` then refused the two
plan records, since a receipt whose bytes change counts as added. A
receipt and a verification record attest the bytes they observed, so
the second form restores every citation and changes the nine files by
the token alone. The cited digests name bytes of earlier commits, none later than
`c55e29c40`, which the evidence README states. A successor file would leave the address in
its predecessor, and these records are retained observations with no
generator, so the edit is in place.

The owner's ruling named a successor or regenerate path for a
digest-bound file, and its approval counted 11 digest refreshes in the
plan records. This change makes neither: no route that keeps the bytes
removes the address, and a refreshed receipt would claim bytes its
revision never held, so the change does less than was approved.

## First independent pass

Gemini Helium medium reads 1c44017ce and reports no finding on six
claims: the token is the only changed byte in eight files and the
README adds one sentence; no tracked file holds the address, in plain
text or in a tracked compressed file; the six JSON files parse and no
script, test, gate or workflow names the nine files; the kept digests;
the README sentence; no other address or credential.

## Second independent pass

Iceman contributor (free) reads the same head with those results.

| Finding | Disposition |
|---|---|
| The edit in place leaves seven records citing digests that the head no longer holds, against the rule that a pinned file keeps its bytes | No change. The owner's ruling removes the address from every tracked file, which no byte-preserving route does; the README names the commit of the cited bytes. |

## Hosted round

Codex reads 7a33d7ff7 and opens one thread.

| Finding | Disposition |
|---|---|
| The README sentence placed every cited digest at `c55e29c40`, and an older plan receipt cites an earlier digest of the README | Fixed. The sentence names earlier commits, none later than `c55e29c40`. |

## Advisor ruling

The Advisor reads 054bbe831. Ruling: sound on its route; the kept
digests stand, and the second reader's finding is a true rule conflict
that the owner's ruling decides.

## Checks

- `git grep` of the address at the head: no file; 144 tracked
  compressed files searched after decompression: no hit.
- `scripts/plan_tracker.py check` and `check --base origin/main`:
  exit 0.
- `sh ci/pr_checks.sh lint` and `types` under the pin interpreter:
  exit 0.
- `tests/ci` at the head and on `origin/main`: 1 failed, 319 passed on
  both, the same seed-provenance test.

## Limits

- The earlier commits of the public history, and the first commit of
  this branch, still hold the address.
- The README sentence speaks for its directory; the note and the
  archived review outside it are cited by digest under the same rule.
