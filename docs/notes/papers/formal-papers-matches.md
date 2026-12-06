# Formal Papers matches

[formal-papers-matches.tsv](formal-papers-matches.tsv) lists the arXiv ids that appear both in the DeepMind Formal Papers
snapshot (the yearly `google-deepmind/formal-papers-20YY` repositories at the commits each row pins) and in the
registered sources of this repository or gororoba-documents-public at f186bc2. Each row gives the versions on both sides,
the formalization permalink, the source links and the scope of its use.

## Scope

- The match is by arXiv id alone. Citations inside files, private sources and topical neighbors without a shared id are
  outside it.
- The snapshot size (24,507 entries) and the basis-sign comparison of the shared library against `cd_core` (5,376
  ordered pairs at 16, 32 and 64 dimensions, zero mismatches) come from an external session and are not replayed here.
- The permalinks were not opened row by row; one pinned snapshot commit (formal-papers-2026 at 1f8a86e) was confirmed
  to exist. No Lean package of the release was built. A formalization that compiles can still state a different theorem than its
  paper or rest on a declared axiom, so a row is a pointer to a statement to read, not a verified dependency.
- The closest row is Chapman-Levin on central products of Cayley-Dickson loops; its note,
  [2603.20495.md](2603.20495.md), records the exact replay against `cd_core`.
- The library module behind the phase-referenced twist readout (`PaperLib/Analysis/InnerProductSpace/PhaseRetrieval`)
  is cited by the [A5 phase reference record](../../evidence/a5-twist-phase-reference/README.md).
