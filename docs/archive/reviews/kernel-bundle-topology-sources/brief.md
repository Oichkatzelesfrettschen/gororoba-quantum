# Review brief: sources behind the kernel-bundle topology records

Read-only review of the branch `sources/kernel-bundle-topology-sources`.

Claims, each with its falsifier:

1. Every `[P]` line of the new and extended notes under `docs/notes/papers/` matches the page image it cites.
   Falsifier: a hypothesis, page number or statement that differs from the page.
2. Every `[I]` or **Inferred** step is a valid deduction from the cited statements. Falsifier: a gap or a
   counterexample.
3. `docs/evidence/a5-kernel-bundles-nullity8/README.md` applies Theorem A of Mostow 1962 within its hypotheses and
   states the open component condition. Falsifier: an application outside the hypotheses, or a missing condition.
4. The ledger rows A5-381, A5-383, A5-385, A5-394 and A5-396 keep their statuses and claims. Falsifier: a changed
   status or a removed claim.
5. Each new `docs/SOURCES.json` record matches its PDF (sha256, bytes, pages) and its rights locator.
   `python3 docs/verify_sources.py` exits 0.
6. The diff holds no local path, no long copied passage and no British spelling outside a quoted title.

The later pass read the two books registered after the first pass (the 1961 volume *Differential Geometry* and
Mimura and Toda 1991) with the first pass's dispositions, and added two claims: the book prints no cell
decomposition of `G_2`, and the second route to `d_6 = d_9 = +-2` is a valid deduction.
