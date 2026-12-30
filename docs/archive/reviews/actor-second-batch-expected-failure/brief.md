# Brief: a strict expected-failure test of the actor admission rule (gororoba-quantum pull request 1553)

Read first: the workspace/AGENTS.md, then the worktree/AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Never run live_run.py, scripts/approved_run.sh or any submission or collection command. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories. Run the test with: GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 /usr/bin/python3 -m pytest -q -p no:cacheprovider tests/gororoba_quantum/test_readout_actor_family.py -k second_batch. Keep each computation under 2 minutes, with scratch files under TMPDIR. The host is loaded, so run one process at a time.

Material: the git worktree the worktree at commit f279201912647618515af53d6bc2fbab2a81ea46. Read the change through git diff origin/main...HEAD. The rule under test is in gororoba_quantum/readout_actor_family.py.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. The test fails under the present rule because admission requires the whole ceiling sum plus reserve before every batch, and for no other reason. Status: computed. Falsifier: the AssertionError that the xfail catches comes from the batch-count or ceiling precondition, or from the harness, so the mark hides a different failure.
2. The strict mark turns the suite red once the rule admits the second batch. Status: hypothesis. Falsifier: a minimal local change of the rule (in a scratch copy) that admits the batch and still leaves the run green or failing in another way.
3. The test reaches no provider, network or credential. Status: claim. Falsifier: a call path that does.
4. The mark states the reason accurately against the rule's source lines. Falsifier: the source.

Report each finding with file and line, a severity, and the command and output behind it. Close with the last line VERDICT: proceed or VERDICT: fix first.
