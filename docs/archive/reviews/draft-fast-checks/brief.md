# Brief: draft pull requests run the fast jobs only

Read the repository's AGENTS.md first. Work read-only: change no file except your report, commit nothing, start no job or
workflow, spawn no subagent.

Material: `git diff origin/main...HEAD` (.github/workflows/pr.yml and four guide files). Branch protection on main requires
the contexts tests, lint, types, contracts, arm (ubuntu-26.04-arm) and arm (macos-26), without requiring the branch to be
current with main.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. On a push to a draft, lint, types and contracts run and every other job is skipped. Falsifier: an event payload or
   expression under which another job runs, or one of the three does not.
2. On ready_for_review, on a push to a ready pull request, on a push to main and on workflow_dispatch, every job runs.
   Falsifier: an event whose github.event.pull_request.draft makes an `if` false, null handling included.
3. No pull request can merge before tests and both arm legs pass on its head: a skipped job never reports a required
   context name, whatever name GitHub gives a skipped job whose `name` holds an expression. Falsifier: a sequence of
   draft, ready, push, rerun or convert-to-draft events that leaves a required context satisfied without a full run.
4. The concurrency group cancels a draft run when the ready run starts, and loses no result that a merge needs.
5. The guide sentences agree with the workflow and with each other. Falsifier: a file that still says every push runs
   every job.

Report a verdict for each claim, then findings ranked by consequence, each with a file and line or a GitHub documentation
quote.
