# Brief: block nulls and the edge component of the TESS GLS arrays (gororoba-quantum, bin_order.py and its record)

Read first: the workspace AGENTS.md, then workspace/reviews.md of gororoba-infrastructure ("The review in order", "Passes") and AGENTS.md ("Code Review Rules"). Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents; run no script that publishes or uploads. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Run code and tests: interpreter "$PYTHON" with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096; commands:

    "$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py --self-test
    "$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py spent --check
    "$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py heldout --check
    "$PYTHON" -B docs/evidence/tess-tglc-star-model/bin_order.py edges --check

git, rg and numpy are available. Keep each computation under 5 minutes, with scratch files under TMPDIR, outside every repository. Draw no random number; use enumerations or the sha256-based pseudo() of the script.

Material: the git worktree you start in, at commit 005acd3b630c76cd68b4cfa0f73e0d31add421db of gororoba-quantum (branch tess/block-sign-null, two commits above origin/main: d09dcb203 the prediction, 005acd3b6 the results). Read the change with git diff origin/main...HEAD.

## Claims under review (each is a claim, not a fact; justify or falsify it)

All paths are under docs/evidence/tess-tglc-star-model/. The record is bin-order-results.md, its prediction
PREDICTIONS-bin-order.md, its script bin_order.py, its data bin-order/spent.json, heldout.json and edges.json.

1. A permutation of the bins of one track leaves its inverse-variance S/N and its Huber estimate unchanged, so a null
   that keeps bin order must act on blocks. Status: derived. Support: PREDICTIONS-bin-order.md "Observable";
   bin_order.py self_test. Falsifier: a track statistic of gls_forced_recovery.py that reads bin order and enters the
   published calibrated scores.
2. sign_tails() returns the exact upper and two-sided tails over all 2^blocks sign vectors, and exchange_tails()
   returns an upper bound of each tail of the composite distribution (each block drawn from one of the offset tracks,
   own track left out). Status: computed. Support: bin_order.py, self_test. Falsifier: an input on which a brute-force
   enumeration gives a larger tail than exchange_tails, or a different tail than sign_tails.
3. The prediction file and spent.json were committed at d09dcb203 before any code path read the amplitudes of
   gls-bins/ed138-12-gls.npz or ed138-104-gls.npz, and heldout.json at 005acd3b6 equals what d09dcb203's script
   writes. Status: measured. Support: git history; "bin_order.py heldout --check". Falsifier: a difference between
   the heldout record of the two commits' scripts, or a spent-field threshold that the held-out numbers visibly shaped.
4. Every number in the tables and prose of bin-order-results.md equals a key of the three JSON files or a number of a
   linked record (gls-robust-results.md, gls-gap-results.md), and each verdict follows from the prediction's stated
   limit. Status: computed. Falsifier: a number or verdict that does not.
5. Over the seven fields at blocks of 8 bins the block nulls run at 2 to 9 false alarms of 84 against an expected 4.2,
   and single-bin signs understate the offset scatter 1.62 to 2.39 times. Status: measured, exploratory for five
   fields. Falsifier: a recount.
6. In ED138 sector 104 the last bin before the orbit gap holds 25.78 of the forward track's raw S/N of 72.23, and that
   explains the failures of BO-1, BO-3 and BO-4 there and why the Huber score lies below the inverse-variance score.
   Status: measured post hoc; the explanation is an inference. Falsifier: the sign z and the contrast z of sector 104
   stay below their predicted ranges with that bin removed, or the Huber weight of that bin is not small.
7. The leading singular component of the 84 by bins offset matrix sits beside a segment edge in all seven fields, and
   bins within 12 of an edge hold 0.78 to 1.05 of the variance of the offset S/N. Status: measured; five fields
   exploratory, EC-1 predicted for two. Falsifier: a recount; or the chance rate of EC-1 is so high (edge bins are
   29 to 46 percent of bins) that EC-1 carries no weight; estimate that rate.
8. The reading "sector 59's offset bias is the nonzero mean loading of that edge component" and the hypothesis that a
   residual changing within a day passes the 1.5 to 5.0 day background lags. Status: hypothesis. Falsifier: any
   retained number that contradicts it; name the cheapest test.
9. Scores "from the bins away from an edge" are labeled exploratory and claim no detection. Status: wording.
   Falsifier: a sentence that states more than its evidence.

## Questions to answer

- Defects in bin_order.py: wrong tail bounds, off-by-one in blocks or edge bins, the leave-one-out median or pool,
  tolerance choices, missing-data bins, byte stability of the JSON across machines.
- Checks that can fail: for each require() of self_test, name a wrong implementation it would still accept.
- Statements wider than their evidence, in the results, the predictions and the README lines added.
- Is any of the three nulls invalid as a null (an exchangeability assumption that the data visibly break)?
- Derivation, mathematics, weakest prediction, and what is missing: which question do these arrays answer that the
  record does not ask? Conjectures with falsifier and cheapest test.
- Record checks: count the require() calls reached by --self-test; tie each sentence of bin-order-results.md to a
  JSON key; list sentences outside any check.

Report ranked by consequence, every finding tied to a file:line, a command with its output, or a derivation, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines. Stop each shell job you
left in the background, then end with a last line VERDICT: proceed or VERDICT: fix first.

## Later pass

The second reader took the same brief at the resolved head 8559d48da, with the first reader's dispositions as
"Findings so far", claims 1, 3, 6 and 7 restated for that head, and the question to check each fixed row against
`git diff 005acd3b6..8559d48da`.
