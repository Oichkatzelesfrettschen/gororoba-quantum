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
