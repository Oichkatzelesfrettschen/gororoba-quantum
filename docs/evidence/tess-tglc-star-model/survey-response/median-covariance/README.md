# Finite source response and covariance after TESS median subtraction

The 200-second covariance score recovers more planted sources in the
opened nine-sector comparison. Sector 111 provides the next unopened
archive test. Its 12.116-day arc falls short of the registered 20-day
minimum. On the separately registered short arc, the stricter frozen
covariance cutoff recovers 6 of 12 plants at 10.4 electrons/s. The
original median benchmark recovers 7 of 12. Both flag zero unplanted
sectors. The short-arc pilot refutes a recovery gain over both controls
at that cutoff in this sector. The full-arc prediction remains untested.
[Original protocol](PROTOCOL.md) and [short-arc protocol](SHORT-ARC.md).

## Fixed background and source response

Every lane uses the existing temporal, frame, row, and column median
reduction. Four detector windows on camera 1 CCD 4 each use 48 accepted
exposures and the same 2,048 moving trajectories. The search compares
8,192 tracks per sector. A static source has no identifiable response
against the fitted static image, so all lanes omit a stationary family.

The two covariance lanes share per-exposure observations, weights,
guard paths, and the source response. The response comes from injecting
a finite source into independent donor images, repeating the median
reduction, and applying the same matched aperture to the difference.
Each lane uses the same empirical covariance diagonal. The full lane
retains one quarter of the estimated off-diagonal entries. A recovery
requires a whole-sector exceedance and a winner within two pixels RMS
of the plant.

## Opened comparisons

| Cohort | Score | Unplanted sectors flagged | Recovery at 10.4 electrons/s |
|---|---|---:|---:|
| 10-minute exposures | Median | 1/6 | 41/72 |
| 10-minute exposures | Finite response, diagonal covariance | 0/6 | 29/72 |
| 10-minute exposures | Finite response, full covariance | 0/6 | 12/72 |
| 200-second exposures | Median | 0/9 | 40/108 |
| 200-second exposures | Finite response, diagonal covariance | 0/9 | 30/108 |
| 200-second exposures | Finite response, full covariance | 1/9 | 63/108 |

Cutoffs use the largest of 19 and 26 calibration maxima respectively,
with a nominal 5% one-sided group rank under exchangeability. The
10-minute full-covariance comparison loses all 17 discordant recoveries.
The 200-second comparison gains 34 and loses one. The signs persist
when the response donors are swapped. Raising the 200-second full
cutoff on the same opened comparison to 8.036912 gives 53/108 with
zero observed flags. This value is retrospective there and frozen
before the sector 111 score test. [Donor and threshold checks](donor-and-threshold.json).

## Sector 111 with the frozen decisions

| Score | Cutoff | Unplanted maximum | Unplanted sectors flagged | Recovery at 5.2 electrons/s | At 10.4 electrons/s |
|---|---:|---:|---:|---:|---:|
| Median | 7.361046 | 5.657453 | 0/1 | 0/12 | 7/12 |
| Finite response, diagonal covariance | 9.789415 | 6.972129 | 0/1 | 0/12 | 4/12 |
| Finite response, full covariance, nominal rank | 7.539291 | 7.657836 | 1/1 | 2/12 | 7/12 |
| Finite response, full covariance, stricter cutoff | 8.036912 | 7.657836 | 0/1 | 2/12 | 6/12 |

All lanes recover zero at 2.6 electrons/s and recover one bright
100 electrons/s control. The stricter covariance decision gains one
26 electrons/s control, as does the median. The diagonal misses it.
The nominal full-covariance decision also recovers that control.

The public archive listed sector 111 when the protocol was frozen.
The checked prefixes for sectors 112 to 114 were empty. Sector 111
has 48 quality-zero 200-second exposures, with the times binding
the shorter arc. Its original full-arc score exits on support before
calculating a detection score. The short-arc run changes the minimum
span and retains the archived pixels, geometry, source, and cutoffs.
The same bank displacement corresponds to a faster angular speed
on a shorter arc. These measurements test a specific transfer.
The reused placements give one sector-level sample. They cannot
certify a 5% false-alarm rate, establish a cadence effect, or qualify
an orbital search. Keep the median model as the benchmark and keep
the full covariance model out of adoption across observing groups.

## Verify and replay

From this directory, run `python3 -I -W error check.py`. The checker
reconstructs the four cutoff decisions from the 38 sector 111
injections and unplanted maxima. It recounts the earlier matched
comparisons, checks the full-arc and short-arc source difference, and
verifies both archived detector cubes against their manifests.

The [sector 111 result](sector111.json), [sector 111 manifest](s111.json),
and [sector 58 donor manifest](s058.json) retain the unrounded values.
The compressed calibration and test records keep their uncompressed
SHA-256 identities. The source archive preserves the actual replay
modules. The pixel replay uses Python 3.14.10, NumPy 2.5.5, SciPy
1.18.1, Astropy 8.0.3, and the `gororoba_quantum` modules at
`c0c67d19546b1ff0da4256623c4c09baf8b2ae9f`. Use a checkout at that
commit and set `TESS_REPLAY_MODULES` to its `gororoba_quantum`
directory before running the commands below.

```sh
set -eu
PYTHON=${PYTHON:-python3}
record=$(pwd -P)
replay_dir=$(mktemp -d)
unzip -q replay-sources.zip -d "$replay_dir"
mkdir "$replay_dir/fresh" "$replay_dir/donor" "$replay_dir/prior"
cp s111.json s111.npz "$replay_dir/fresh/"
cp s058.json s058.npz "$replay_dir/donor/"
for item in calibration200 test200; do
    gzip -cd "$item.json.gz" > "$replay_dir/prior/$item.json"
done
cd "$replay_dir"
PYTHONPATH="$TESS_REPLAY_MODULES" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
    "$PYTHON" -B -W error short_arc.py evaluate . prior donor
cmp "$record/sector111.json" result.json
```

The last command compares the replay in the recorded numerical
environment. A different numerical library or CPU can change low
floating-point bits. Verify the scientific decisions separately
before treating a byte difference as a change in recovery.
