# Adversarial read: wide-score cost decomposition and member count

You are an adversarial reviewer. Read only; change no file, run no GPU, provider or cloud job, install nothing, spawn no
subagents. Commands allowed: ls, cat, rg, git log, git diff, python3 for arithmetic on numbers you read. Working tree:
WORKTREE (a gororoba-quantum worktree at commit 7d3c005b0). Read the workspace AGENTS.md and
WORKTREE/AGENTS.md first.

## Targets (git diff origin/main...HEAD)

1. docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-decomposition.md: a proposed first-principles decomposition of a wide cross-sector
   shift-and-stack score, with candidate cuts C1 to C8.
2. docs/evidence/tess-tglc-star-model/blind_s19_ccd3_wide_member_count.py, its prediction record PREDICTIONS-blind-s19-ccd3-wide-member-count.md and
   its results blind-s19-ccd3-wide-member-count-results.md, with the three retained JSON outputs.
3. docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-decomposition-gpus.json (measured device properties and copy rates).

Supporting sources: docs/evidence/tess-tglc-star-model/blind_s19_ccd3_cross_score.py (generators, Lattice, enumerate_slab, prefilter_model, admit,
halton, Frame._params), docs/evidence/tess-tglc-star-model/blind_s19_ccd3_pattern_census.py (sample_slab), docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-fused-scorer.md and
docs/evidence/tess-tglc-star-model/wide-fused-unit/*.cu, docs/evidence/tess-tglc-star-model/blind-s19-ccd3-wide-pattern-census-results.md and the census wide JSON.

## Primary task: break the decomposition, and find cheaper algorithms

Attack each candidate, then search for algorithms the note misses that cut the measured terms (host box splitting
1.87e6 s, admission tests 5.9e5 s, strip tracks 4.8e5 s, leave-one-out with maxima 4.4e5 s, gather 8.0e4 s). Push in
particular on: using every SM, warp and shared-memory slice of the GPU as its own work unit (per-SM queues,
warp-cooperative gathers, persistent kernels), any granular library already in this repository or on PyPI or GitHub
that implements a step, and algebraic structure of the lattice (rows, planes, convexity) that shares work across
members. For each proposal give the term it cuts, the mechanism, an estimated unit with the numbers it rests on, and
the cheapest falsifying test.

## Claims, with their support and falsifiers

- K1 (measured): the plane-by-plane count reproduces the census on wide slabs 1 to 5 within 3 percent and the continuum
  control reproduces sizing.json; narrow calibration 7.956e7 against 79,629,356. Falsifier: an arithmetic or estimator
  error (weights, extents, Halton range, in-cube test, admission) that would make the agreement coincidental.
- K2 (inference): on slabs 1 to 4 the lattice holds one plane along axes 4 and 5 because their cube extent spans under 2
  planes. Falsifier: lattice_for or the family build placing points at other integer offsets (lo/hi padding) or a
  lattice origin not at the cube center.
- K3 (measured plus inference): the leave-one-out step's 2.14 ns a member a realization moves about 1,100 bytes per
  element at the measured 5.19e11 B/s copy rate, so it is implementation-bound. Falsifier: a misread unit (per member
  versus per member-realization) in the fused record.
- K4 (inference): C1's row intervals select exactly the census's single-cell prefilter passes. Falsifier: a difference
  between the census prefilter (unit-cube check, model about the slab center, 16 bins, slack 0.5) and the row interval.
- K5 (inference): the combined projection of 2.3e5 s (1.5 days on both GPUs) follows from the stated units. Falsifier:
  an arithmetic error or a term left out.
- K6: every citation in the note's Prior work section names the work it describes.

## Output

Your reply is the report: Markdown, at most 1,500 words. Section 1: findings against the targets, each with file:line,
the claim it breaks, evidence and a fix, ranked by severity. Section 2: missed algorithms or GPU decompositions, ranked
by expected wall-time gain, each with term, mechanism, estimated unit and falsifying test. Mark any statement you did
not verify against a file as unverified.
