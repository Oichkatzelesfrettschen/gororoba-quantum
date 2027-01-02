# Brief: the detection rank of a TESS follow-up on sixteen images of each chip, and the batched reader that read them

Read first: gororoba-infrastructure/workspace/AGENTS.md, then AGENTS.md. Work read-only: edit no tracked file and add no file to the worktree; never commit, push, stash, submit to a provider, publish or start a cloud resource; spawn no subagents. Read no credential, key, token or login file (~/.ssh, ~/.config, ~/.aws, ~/.oci, ~/.netrc, any auth.json or .env) and nothing of the private documents repositories (gororoba-documents-private, gororoba-documents-technical). Do not use the GPU. The host is loaded: keep each computation under 3 minutes and on one thread, with scratch files under TMPDIR outside every repository.

Interpreter: python. Tests: `cd the worktree && CUDA_VISIBLE_DEVICES= python -m pytest -q -p no:cacheprovider tests/test_more_images.py`

Material: the git worktree you start in, the worktree; read the change with `git diff origin/main...HEAD`.

Files: docs/evidence/tess-tglc-star-model/injections-moving-sun/{more_images.py,best_member_batched.py,PREDICTIONS-more-images.md,RESULT.md,best-member/more-images.json}, tests/test_more_images.py, tests/test_best_member_batched.py. The form that the batched reader replaces is best_member_eight.py beside it.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. more_images.py applies the rule of PREDICTIONS-more-images.md as written: unit, limits, strict or non-strict bounds, extension, images left out. Status: computed. Falsifier: one input on which the script and the text differ.
2. best_member_batched.read returns what best_member_eight.read returns. Status: measured on 4,000 recorded tracks and by a CUDA test that splits the chunks; the form before the last change returned all 32,000 rows of the record again. Falsifier: an input class (ties, a member off the image, an empty group, a chunk split, a large index) on which the sums, the order of float32 additions or the counts differ.
3. Every figure and word of the new section of RESULT.md follows from best-member/more-images.json. Falsifier: a figure that does not return from the record.
4. The conclusion, that the rank serves detections at a mean of 0.72 and 0.81 percent with upper limits of 1.21 and 1.12 for skewed shares (1.02 and 1.12 by the committed rule), is no stronger than the data. Falsifier: an unstated condition, a wrong unit of independence, or a limit whose coverage falls short for shares of this shape.
5. Changing the reader and the source of the fields after the prediction was recorded, as the two amendments state, could not favor an outcome. Falsifier: a path by which a share was seen before.

## Questions

- What is the weakest sentence of the new section, and what should it say?
- Which failure of the scorer, the record or the reader would the tests miss?

Give each finding a severity, file:line and the command or quotation that shows it. End with the line `VERDICT: proceed` or `VERDICT: fix first`.
