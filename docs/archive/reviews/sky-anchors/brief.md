# Independent review of sky anchors

Read only the public checkout at 33837cac3. Review the change in
docs/evidence/tess-tglc-star-model/sky-anchors and docs/PYTHON.md.
Check git status and the commit. Read RESULT.md and test the claims
against code and retained values. Work read-only. Leave tracked and
untracked files untouched. Avoid credentials and private documents.
Use no network, publishers, provider jobs, cloud resources, MCP,
subagents or builds. Raw archives reside elsewhere. In the evidence
directory run sh -n replay.sh and use jq on the records. Test
jq -e '.each_exposure == .images and .complete <= .total' visits.json.
Use git show for other public sources if sparse.

1. Test the measured stellar medians against core.json. Find leakage
   from the test cells or a missing condition on the absolute claim.
2. Compare census.py and refine.py against the stated coverage. Look
   for a frame, unit or indexing error that changes veto admission.
3. Recompute the pole reflection and challenge the proxy interpretation.
4. Check training cut isolation and short-arc errors against arcs.json.
5. Challenge the fresh visit count, score, effective controls and
   rank denominators with visits.py and visits.json.
6. Check the sign ordering and numerical gate. Test the replay contract,
   performance claims and import inventory against their generators.

Give file and line, severity, evidence, mechanism, falsifier and smallest
repair for each finding. Seek a missed failure shared across results.
Give a concise report within three minutes. End with VERDICT: proceed or
VERDICT: fix first.

# Later pass on 62dfeaaac

Review only the public change in docs/evidence/tess-tglc-star-model/sky-anchors.
Static read only. All necessary excerpts follow. Use at most one shell call
for git status and sh -n on the replay if useful. Use no other tools,
edits, builds, network, publishers, private files, credentials, subagents
or providers. Return a concise written verdict within 90 seconds.

The first review challenges the plate intercept, uncertainty columns,
spin ambiguity, insufficient arcs, shared night controls and sign
independence. The resolved head separates raw WCS from a frozen plate
and counts missing stars. All six response headers confirm the two
columns and units. The parser now checks both and rejects exchanged
headers. Depth remains ambiguous. The two-observation rows report
insufficient data. The night test distinguishes a fixed location from
a search. Aer now checks real maxima independently.

Try to refute those dispositions. Find any remaining training leakage,
denominator mismatch, sign convention error, incorrect claim or broken
gate. Check paired centroids and ranks against the records. Cite the
file and mechanism and give the smallest repair per finding. Write the
report directly in fewer than 400 words. End with VERDICT: proceed or
VERDICT: fix first.
