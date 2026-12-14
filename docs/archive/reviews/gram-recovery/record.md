# Gram recovery review

The T3 brief at 7edac774d asks whether the extra bit, phase orientation
and worker paths survive falsification. The acting review compares
the row coordinates to phi_row and checks negative residuals. Neon,
Go Muse and Zen HY4 find gaps in the controls. All inspect the same
snapshot, so their agreement supplies one source check.

* An even trace and a diagonal residual cannot detect a lost high bit.
  Commit 279f33cde requires a separate canonical trace residue, checks
  its low bits and distinguishes 0 from 16I at dimension eight with
  identical low entries. The caller still supplies the true high bit.
  The inverse returns residues. Integral solvability at odd primes
  remains separate.
* Aggregation hides sign reversal. The original oracle uses cd_sign
  directly and shares that table with triple_sign. The replacement
  computes each basis sign from recursive doubling and checks the
  single-triple histogram as well as the aggregate. The seven kites
  supply 9,240 ordered observations with overlaps.
* The default pool threshold leaves 31 blocks serial. Eight blocks
  now trigger the parallel route. Pytest limits each process to one
  worker. A separate process with GOROROBA_WORKERS set to 1 then 2
  runs perturb((d,j)) for d in (16,32) and j in (-1,1) and matches
  the unpaired rows in all cases. The local review focused suite passes
  22 cases with warnings fatal, including invalid triangle and
  precision controls. Pinned Ruff formatting, lint and mypy pass.

Zen DeepSeek, Vibe and Grok reach the six-minute limit without a verdict.

Hosted review identifies a serial census loop. The reduction now
maps batches of 128 triples in windows of 8,192 and merges partial
histograms. The outer kite comparison uses a threshold of two.
A one-shot iterator of 8,193 triples checks the final partial window.
All 23 focused tests pass. Standalone one-worker and two-worker
runs agree on both the census and the recovery checks.
