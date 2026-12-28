# Adversarial review: gororoba-quantum pull request 1518 (tier T3)

Read first: the repository's own AGENTS.md (this is a detached worktree of the reviewed head; the workspace guide sits one directory above the primary checkout and is not in this tree).

You are in a detached git worktree of the reviewed head. You may run git, python3, pytest and the repository's own checks (set PYTHON to a python3 with numpy and pytest; GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096). Edit no tracked file, start no provider job, fetch no image from any archive, spawn no subagent, open no credential file. Report findings only.

## Target

git diff origin/main...HEAD (six commits, head 76ae8e272): "tess: whole-region ZTF search of (2015 AB309) with a replay check".

Files under docs/evidence/tess-tglc-star-model/: ab309_ztf_region.py (commands plan, fetch, controls, inject, rehearse, read, replay), ab309_ztf_family.py (orbit covariance, the family of 922,317 tracks), ab309_ztf_route.py (image handling and the score), PREDICTIONS-ab309-ztf-region.md, ab309-ztf-region-results.md, ab309-ztf-region/ (rules.md, the retained JSON and TSV outputs, SHA256SUMS), README.md (one paragraph); tests/test_tess_ab309_ztf_region.py (11 tests on synthetic frames).

Background a reader needs: the search stacks ZTF difference-image cutouts along trial tracks of a trans-Neptunian body over the 3 sigma domain of its orbit covariance. Bar 1 is the largest of 14 control translates of the family; bar 2 the largest of 200 whole-night permutations with the known source's samples dropped. The read of the region ran once, armed by a flag that rules.md fixes. The fetched cutouts (1.3 GB) are not in the repository, so replay cannot run here.

## Claims, each with its support and what would refute it

1. Every number of ab309-ztf-region-results.md follows from the retained files of ab309-ztf-region/ (read-region.json, inject.json, clean.json, rehearsal*.json, family-check.json, plan-summary.json). Refute: a cell or sentence that a retained file contradicts, or a number with no retained source that is not marked as such.
2. rules.md is the file fixed before the read: its sha256 is abc1f4a0257450d4706ce22a6a03cffd9fa9f6386ded6993619690c035bcf407, and SHA256SUMS verifies every file it lists. Refute: sha256sum -c fails, or a retained output is missing from the list.
3. The code implements what rules.md and the prediction record state: the family domain, the two bars, the veto radius, the vetting lines, the arming flag of the read. Refute: a rule the code computes differently, or a rule the code omits without the results note saying so (the pull request body names one omission: the catalog check of listed places away from the known hit).
4. The read can run armed only by the flag, and a rehearsal cannot touch the region. Refute: a code path that reads region values without the flag.
5. The fetch treats the archive as untrusted: host allow-list or redirect check, a byte cap, a response-size limit, and paths contained under the output directory. Refute: a URL, redirect or file name from a response that reaches the file system or the network unchecked.
6. The 11 tests hold the mechanisms: each of these single changes fails a test: the clip of the score removed; the bilinear weights swapped; the mask not applied; the veto radius zero; the night permutation seed ignored; the family boundary members dropped; the arming flag check removed; the redirect check, the byte cap or the response limit removed; the replay comparison disabled. Refute: a mutation of that list, or another one-line change of a score, mask or comparison, that leaves the tests green (try three of your own choosing, restore the file after each, and leave the tree clean).
7. Random numbers: every seed the code uses is either fixed by a retained digest or drawn through the repository's seed ledger; "$PYTHON" -B ci/seed_provenance.py --shrink passes. Refute: a new unrecorded seed.
8. No local path, host name, private fact, session or agent wording, or pool id appears in the added lines; the text is American English without emoji. (rules.md and the prediction record keep their original bytes and use the word "parent" once for the reviewer that ordered the read.)
9. The prediction record and the results note are honest about order: what was fixed before the read, what was read once, what is a copy of an earlier run's output and what was not rerun through the ported code. Refute: a sentence that claims more.
10. The statistics claims are sound: bar 1 from 14 control translates has a level of 1 in 15 for a family maximum above it; the recovery fractions come from the injections stated; the statement that no other source of r 23.1 or brighter moves on a family track follows from the injections and bars. Refute: an inference the retained numbers do not carry.

## Attack order

Each sentence of the results note against the retained file that should carry it; each control for a way it passes for the wrong reason; the fetch and replay code for unchecked input; the tests for mutations they miss; the derivation of the family (lattice basis, covariance directions, boundary) for an error that would shrink the domain silently.

## Output

A list of findings, each with file, line, the defect, a concrete failing scenario or the command that shows it, and severity (blocking, should-fix, nit). Then one line: findings N. A claim you could not check is listed as "not checked" with the reason.
