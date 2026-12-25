# Review record: the personal-path guard reads stored bytes

Subject: `ci/local_path_guard.py`, pull request 1455, tier T3. The brief gave five claims, each with its falsifier: no added path
passes, the guard starts no command a repository configures, no clean commit is refused, file and line are right, and
each test can fail.

## Readers

| Reader | Commit | Outcome |
|---|---|---|
| agy, lighter model | `93fdd8905` | `core.fsmonitor` ran a command; prefixes and quoting changed the reported file; a link was reported twice |
| opencode, Iceman | `93fdd8905` | The same `core.fsmonitor` and file-name findings |
| opencode, Beam | `93fdd8905` | Discarded: it edited the guard in the shared worktree and judged its own copy |
| agy, gemini-4-neon-high | `0b23a0084` | A rename from a binary file hid a path; `diff.submodule=diff` ran commands of a submodule; a crafted file ended in a traceback |
| opencode, paid DeepSeek | `0b23a0084` | Quoted file names; `--tracked` misread a colon and color |
| agy, gemini-4-neon-high | `27eefcfe4` | Commands: none ran. Conflicted file, invalid bytes, partial clone, `--tracked` from a subdirectory, one test that cannot fail |
| opencode, paid DeepSeek | `27eefcfe4` | Commands: none ran. The partial clone, `--tracked` and test findings again |

No outside reader but the hosted round read `48180a561` and `afd88a407`, which fix the findings on `27eefcfe4`; the Advisor
read both and upheld the dispositions below.

The findings on `0b23a0084` share one cause: the guard parsed a patch that the repository's settings shape. Commit
`27eefcfe4` reads the stored blobs instead, and later readers read separate worktrees.

## Findings on 93fdd8905 and 0b23a0084

| Finding | Disposition |
|---|---|
| `core.fsmonitor` runs a command from the guard | Fixed, with a test |
| Prefix, order, quoting and color settings change the reported file | Fixed, with tests: file names come from `-z` output |
| A file that becomes a link is reported twice | Fixed, with a test |
| A rename from a binary file hides an added line | Fixed by reading blobs, with a test |
| `diff.submodule=diff` runs a submodule's commands and refuses a clean update | Fixed by reading blobs, with a test |
| `--numstat` with `-U0` carries patch text: a crafted file ends in a traceback | Fixed: the call is gone |
| A colon in a file name misplaces the line number of `--tracked` | Fixed, with a test |
| A pure rename passes with its old lines | Boundary: HEAD already holds them |
| A file made text by an attribute was read despite its NUL | Fixed: attributes take no part |
| `--tracked` flags a file with a NUL that `--staged` passes | Boundary on the refusing side: `--tracked` reads source suffixes alone |
| The test for one prefix setting fails for the quoting | Fixed: the prefix and file-name cases are separate |

## Findings on 27eefcfe4

| Finding | Disposition |
|---|---|
| A conflicted file's HEAD lines excuse the same line in another file | Fixed, with a test |
| Conflicted content itself is not read | Boundary: git refuses to commit an unmerged index |
| Lines that differ in an invalid byte compare equal | Fixed, with a test |
| A partial clone refuses a clean merge | Fixed: missing staged content is named on stderr and passes, since git commits it only where the remote holds it |
| A partial clone counts old lines as added when HEAD's version is missing | Boundary: fetching would run the transport the repository configures; the refusal names the cause |
| `--tracked` depends on the current directory and `grep.fullName` | Fixed, with a test |
| The `grep.column` case cannot fail | Removed with its option, which changes no result |
| Cases that pass on every version | Kept: they state what held before |
| `--tracked` misses a file with `working-tree-encoding` | Boundary: it reads the checked-out file; `--staged` reads the stored one |

A later read by the author found that a `git cat-file` which stops early could hang the guard or pass a file as absent.
Both end in a failure now, with a test.

## Checks

Read on the code of `afd88a407`:

- 50 tests pass; 36 of them fail on the earlier guard. Each of five mutations fails a test that names it.
- Replay against the earlier guard: the newest 200 commits agree, and on 51 commits that add or remove a home path
  pattern both guards refuse the same 23 with the same lines.
- Real `git commit` through the global hook, in a scratch repository with a planted converter: plain, `-a`, with a file
  name, and in a linked worktree. The earlier guard passes the home path and runs the converter each time; the new one
  refuses each and runs nothing. A clean commit passes.
- `git commit` refuses an index whose content is missing ("invalid object"), so the notice in place of a refusal hides
  nothing outside a partial clone.
- The pre-commit framework and its trufflehog hook start no converter in the same setting.
