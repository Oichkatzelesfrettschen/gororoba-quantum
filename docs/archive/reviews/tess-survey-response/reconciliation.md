# Survey response and selection limits

The T3 review covers the [analysis](../../../evidence/tess-tglc-star-model/survey-response/RESULT.md)
after PRs 1530 and 1535. The primary checks compare the input manifests,
selection denominators, falsifiers and withheld openings. The acting
session reconciles the findings against the source. The Advisor tool is
unavailable. The native checks and the two independent reads use the same
measurements and supply no additional astronomical detections.

## Native findings

- Require frame identity, containment, finite joint scores and trajectory
  identity across the two senses. Freeze the reversed center and controls
  before reading the forward center. Commits 9ed3346a0 and 2abdb2954
  implement those checks. The control replay precedes opening.
- Distinguish detector coordinates from edge margins. At 829b149d8 the
  physical SDSS edge is half a pixel outside the first column. CADC HTML
  links all four Tautenburg frames. Their negative margins disqualify
  them from a brightness test.
- The native reread at 381be5178 verifies the 13/289 lower bound across
  completions of missing scores. The bound keeps all target exposures
  for each known control-night. It applies only to this lattice.

## Neon high at 829b149d8

The launcher detects a concurrent worktree configuration entry. The
reviewed commit and tracked files remain unchanged. The five findings
receive the following dispositions at 381be5178 and 0c17e67ce.

1. The archive statistic combines 17 nominal apertures. Nine lack infrared
   calibration. Only 50 common controls remain. The rank is unresolved.
2. The parent evidence index links the result and its registrations.
3. The forward-only comparison changes the rank from 64/81 to 45/81.
   Requiring the same nights per track at every position gives 66/81.
   All 1,305 tracks still qualify. The original decision survives.
4. The complete-exposure bound and symmetric nightly scaling address
   unequal support. The shared reference remains a source of covariance.
5. The reproduction list distinguishes stdout comparisons and built-in
   checks. The pixel plants and full matched-site experiment remain open.

## OpenCode Go Beam high at 0c17e67ce

1. The registration explicitly includes the reversed center. Only the
   forward center stays sealed. Removing the reversed center (3.206152)
   leaves the same maximum 5.488526 among the 80 displaced controls.
2. The result already describes 17 nominal apertures. The pull request
   uses the same wording. Calibrated infrared depth remains open.
3. Sixty-three of 80 displaced controls reach the forward maximum. The
   target occupies one additional rank. Adding one to the numerator
   alone would give 81/80 when all controls win. Keep 64/81.
4. The all-night complete-track comparison remains unresolved. Only two
   tracks cover the target's 308 nights.
5. The independent calculation reproduces both sensitivity ranks.
6. The ideal linear trials omit the image processing stages. Keep the
   384-case design separate from measured recovery.

The focused suite passes 61 tests. Pinned lint, format and type checks
pass. Full image-injection campaigns and an MPC report remain outside
the completed measurements.

## Projection and reader checks

At 6566d7366 the hosted review finds two independent serial state
projections and shared photometry inside the evidence scripts.
The ordered worker now projects each state at both epoch sets.
The 513-state and 567-state banks reproduce the original window record.
The shared reader in `gororoba_quantum/tess/archive_photometry.py`
takes explicit offsets and image inputs. The optical, infrared and joint
records reproduce with the original projection.

The Neon falsifier also triggers on all nine complete infrared apertures.
The [distortion replay](../../../evidence/tess-tglc-star-model/survey-response/archive-tnx.json)
changes the common count from 50 to 45. Both counts leave the rank unresolved.
The new inverse check brings the focused suite to 62 passing tests.
