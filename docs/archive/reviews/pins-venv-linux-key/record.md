# Pinned venv cache key review

The T3 brief challenges three claims. No workflow or composite action
selects a macOS runner. The cache key of every Linux runner keeps its
bytes, so each saved cache still restores. No test or gate pins the
removed expression.

## First independent pass

Gemini Neon high reads 03e0d578f and finds no defect in the three
claims. Its worktree remains clean. All 16 jobs of the seven workflows
run on `ubuntu-26.04` or `ubuntu-26.04-arm`, and the key equals, byte
for byte, the key that `quandela-record-watch.yml` and
`quandela-schedule.yml` restore by hand.

| Finding | Disposition and evidence |
|---|---|
| F1, three tests of `tests/ci` fail on the head | Boundary. The same three fail on `origin/main` f81ccfe70 and none reads the action: the runner-image declaration of 14 replayed records, shard 6 of the seed accounting, and the module-name partition of the sources gate. |

## Second independent pass

DeepSeek V4.1 Flash high reads 03e0d578f and confirms the three claims.
The dispositions refer to 3a6185102.

| Finding | Disposition and evidence |
|---|---|
| S1, `docs/PYTHON.md` names macOS runners twice | Fixed. Both sentences name the Ubuntu runners, x64 and arm64. |
| S2, a comment of `full.yml` names macOS with Accelerate | Fixed. The comment describes the one arm64 Linux job. |
| S3, `macos-26` in `docs/runbooks/ci-runtime.md` and `tests/platform_expectations.py` | Boundary. Those are retained measurements and local platform guards, and select no runner. |

## Advisor ruling

The Advisor rules last and accepts every disposition. The digest of
`docs/PYTHON.md` before the edit matches no tracked pin. Direct
evidence that no cache is rebuilt is the cache step of the arm lane in
this pull request's own `pr.yml` run.

## Validation

- `actionlint .github/workflows/full.yml`: no output.
- `tests/ci/test_pins.py` and `tests/ci/test_native_numeric_path.py`:
  13 passed.
- `ci/check_us_spelling.py origin/main`: pass.
- The whole suite: not run locally.
