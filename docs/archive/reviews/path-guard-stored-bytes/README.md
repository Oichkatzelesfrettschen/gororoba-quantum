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

The findings on `0b23a0084` share one cause: the guard parsed a patch that the repository's settings shape. Commit
`27eefcfe4` reads the stored blobs instead, and later readers read separate worktrees.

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

- 50 tests pass; 36 of them fail on the earlier guard.
- Replay of 51 earlier commits that add or remove a home path pattern: both guards refuse the same 23 with the same lines.
