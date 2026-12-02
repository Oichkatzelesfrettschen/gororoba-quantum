# Review record: Tuna-17 case inventory (FC-037)

The owner chose `codex` on gpt-daybreak-blue-latest at high effort on 2026-11-29. It ran read-only at 087942e87. Its sandbox blocks sockets, so it recomputed with git only. The Advisor reviewed last.

## Findings and dispositions

1. The note claimed digest equality in 324 runs, but 314 of the 324 top-level receipts carry `cases_sha256`, and fourteen receipts sit in nested directories (codex). Fixed, and recomputed: equality holds in all 314, with 0 mismatches.
2. The "built but not run" section mixed attempted runs with unsubmitted batches (codex). Fixed: the section names attempted and incomplete runs, and "never submitted" now reads absent from main's retained runs.
3. The projector proposal binds through its run's `submission.json` and a shared `cases.json` blob, not a campaign digest (codex). Fixed.
4. Advisor, last:
   - The lab host's worktree, the non-archive branches and the compute-host worktrees are unread, so FC-037 stays open after this record.
   - Of the fourteen archive branches, two touch Tuna-17 paths.
   - The by-name binding of the ten digest-less receipts and the nested receipts are stated as unchecked.

## Hosted review

One Codex round on the pull request.

1. P1: the review record had no inbound link, so a reader following the documentation map could not reach it. Fixed in 9576e486a: the inventory note links its review record. The review records of PRs 1084 and 1085 and of gororoba-math PR 165 gained inbound links in the same round.

## Validation

`scripts/check_markdown_links.py` passes on the compute workstation.

## Second pass (gororoba-quantum PR 1108)

The owner chose grok, codex and opencode as reviewers and agy gemini-4-neon-high as the red team, on one brief shared
with PR 1109 and gororoba-math PR 166. The Advisor reviewed last.

1. The second-pass reads had no commands or recoverable sets, and "eight" branches named none (codex, grok, agy).
   Upheld: the note names the 13 non-archive branches and gives the three commands. Every checkout was reread over all
   of `results/quantum_inspire/`, `runs/` included, and with the lab host's run-script directory searched for
   `cases.json`, `campaign.json` and `submission.json`.
2. The note named worktrees and a home-relative host path, which a public repository keeps out (agy). Upheld: they are
   removed.
3. The note said main holds `results.json`, `provider-failure.json` and `raw/` for each of the six runs, but the
   0630Z and 0700Z launches hold `provider-failure.json` and the others `raw/` (agy). Upheld: corrected.
4. "Absent from every location read below" widened the never-submitted claim beyond the run reads (agy). Upheld: the
   sentence now names the main runs and the lab host's run directories, and the other locations as read for any
   change under `results/quantum_inspire/`.
5. The reviewers' own hosts showed other worktree counts (grok, opencode). The counts are those of the build host and
   the compute workstation at the time of the read; a reviewer's checkout set is a different host or time.
6. The Advisor, last: the first and second sweeps disagreed on one compute-workstation worktree, the second sweep
   discarded errors, the lab host's primary checkout was unread, and the host set was unstated. Each is now read:
   - The disputed worktree reads clean, with errors shown: detached HEAD, no change under `results/quantum_inspire/`.
   - The lab host's primary checkout holds 12 untracked run directories whose 104 files are on main with the same sha256.
   - The note names the host set from the infrastructure chart.

Validation: `scripts/check_markdown_links.py` at d983a51f5 on the compute workstation, 1650 files resolve.
