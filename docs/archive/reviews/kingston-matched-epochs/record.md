# Matched Kingston epoch review

The review targets the [reference design](../../../evidence/kingston-matched-epochs/README.md), pinned archive reads, correction
placement, counterbalanced order, and executor time audit in commit
`7bd08d5d2`. The branch carries an offline reference and a descriptive
time contrast. Hardware transport and inferential admission remain
follow-up work.

The [matched-epoch design](../../../evidence/kingston-matched-epochs/README.md)
records the acquisition requirements and the retained timing limits.

| Claim | Falsifier and disposition |
|---|---|
| A retained input or timing receipt changed | Independent digests bind the record, QPY, and timing payload. A mutated job path fails the record digest before path construction. |
| The published order fabricates extra timing observations | PUB order and chunk membership pass independent checks. One executor chunk yields zero eligible time epochs. |
| Rotation reverses arm order | The first arm uses the stable pair index and epoch parity. Each pair reverses at every epoch. |
| Aggregate attenuation identifies a physical phase | A signed X/Y witness and a separate transport review are acquisition requirements. |
| A future executor exposes partial PUB outcomes | Scalar-only binding rejects ambiguous parts. The aggregate and chronological outcomes require separately bound inputs. |

The first Neon high read of `037f3d52a` timed out without a verdict. The
acting check compared the archive-selected members, fixtures, and scope
claims. A known failure of the initial schedule was fixed before the
reviewed head. The public Nemotron 3.5 Super VL reader returned no
findings on `7bd08d5d2`. Its report confirmed the digest checks, lack of
provider submission, pair reversals, separate name and membership checks,
and chronology boundary from the supplied patch. The acting
reconciliation verified those claims against the archived data and tests.

The final Python delta passed the pinned type check and bounded tests in
the Qiskit 2.6.2 environment. The archive replay emitted 124 templates
and a plan with 992 publications, 507,904 shots, and one recorded window
per source. The hosted lint, types, and spelling checks passed on
`7bd08d5d2`.

Hosted Codex found that readers could not reach the reference design from
the documentation map. The review index links this record, which now
links directly to the design.
