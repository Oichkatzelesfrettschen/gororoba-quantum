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
That finite difference measures the donor response at 10.4 electrons/s.
It supplies an empirical template for every flux and placement in the
search. The reduction and guard covariance are fitted again on each
injected science tile.

For a trajectory, let `z` be the vector of normalized aperture scores,
`q` the donor response multiplied by the square-root precision per
exposure, and `C` the regularized guard covariance. Both lanes compute
`zᵀ C⁻¹ q / sqrt(qᵀ C⁻¹ q)`. The diagonal lane uses only the diagonal of
`C`, so the pair measures the effect of including temporal correlations
in this score and its separate cutoff.

Each covariance lane uses the same empirical covariance diagonal.
The full lane scales every estimated off-diagonal entry by 0.25. A
recovery requires the best track within two pixels RMS of the plant
to score strictly above the sector cutoff and every competing track
outside that radius, including tracks on the other tiles.

## Opened comparisons

The [opened-cohort protocol](OPENED-PROTOCOL.md) defines the matched
comparison and identifies the calibration, donor, and comparison roles.

| Cohort | Score | Unplanted sectors flagged | Recovery at 10.4 electrons/s |
|---|---|---:|---:|
| 10-minute exposures | Median | 1/6 | 41/72 |
| 10-minute exposures | Finite response, diagonal covariance | 0/6 | 29/72 |
| 10-minute exposures | Finite response, full covariance | 0/6 | 12/72 |
| 200-second exposures | Median | 0/9 | 40/108 |
| 200-second exposures | Finite response, diagonal covariance | 0/9 | 30/108 |
| 200-second exposures | Finite response, full covariance | 1/9 | 63/108 |

Cutoffs use the largest of 19 and 26 calibration sector maxima,
respectively. Exchangeability gives a one-sided rank bound of 1/20
and 1/27 with strict exceedance. This bound concerns a new sector
drawn from the calibration population. The 10-minute full score
loses all 17 discordant recoveries relative to the diagonal score.
The 200-second comparison gains 34 and loses one. With alternate
donors and recalibrated cutoffs, full and diagonal recover 14/72
and 28/72 at 10 minutes, and 58/108 and 40/108 at 200 seconds.
The alternate full lane flags zero 10-minute sectors and one
200-second sector. Raising the original 200-second full cutoff on
the same opened comparison to 8.036912 gives 53/108 with zero observed
flags. The strict exceedance rule guarantees zero flags at the sample
maximum in the group that supplies it. This value is retrospective
there and frozen before the sector 111 score test.
[Donor and threshold checks](donor-and-threshold.json).

The 10-minute full score loses to the diagonal score in five sectors
and ties in one. At 200 seconds the nominal full score beats the
diagonal score in all nine sectors. At the stricter cutoff it beats
the median in seven sectors, ties in one, and loses in one. Holding
the cutoff fixed and omitting any one of the nine leaves a gain of
8 to 14 recoveries over the median. This diagnostic locates the gain
across the opened cohort. The cutoff was chosen on that same cohort.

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
the shorter arc. A metadata-only recheck on December 28, 2026 lists
8,228 camera 1 CCD 4 files with 19.465 days between the first and last
filename timestamps. The original full-arc score exits on support
before calculating a detection score. The short-arc run changes the
minimum span and retains the archived pixels, geometry, source, and
cutoffs. The frozen scripts measure the admission span from exposure
starts. The receipt and the full-arc replication rule use midpoints.
The two sector 111 spans agree to the reported precision.
The same bank displacement corresponds to a faster angular speed
on a shorter arc. The reused placements give one sector-level
sample. At 10.4 electrons/s, every miss in the two opened cohorts
and the sector 111 pilot falls below or at its lane's cutoff. No
above-cutoff plant loses to a competing track at this flux. This
identifies the threshold as the observed failure point for these
plants and this bank. A different search volume may change which
failure dominates.

## Full-arc transfer decision

Keep the median reduction and score as the benchmark. The 10-minute
loss against the matched diagonal control argues against adopting
full covariance across observing groups. The 200-second improvement
in the opened cohort motivates a fresh full-arc test. Sector 111
tests short-arc transfer and leaves that full-arc question open.

Use new sectors that meet the registered 20-day and 200-second
support criteria. Fix the cohort and exclusion rules before reading
candidate scores. Retain the registered footprint, 48 exposures,
8,192 trajectories, donor and all four cutoffs in [the protocol](PROTOCOL.md).
Report paired wins and losses by sector, the count of unplanted
sectors that cross each cutoff, and which plants miss the cutoff or
lose to a competitor. The primary comparison requires a recovery
gain over both controls at 10.4 electrons/s with no added unplanted
flags. Report dependence between sectors separately. Even zero flags
would need 59 independent sectors to put a one-sided 95% binomial
upper bound below 5%. With one unplanted sector and zero flags, the
upper bound is 95%. Treat a smaller cohort as a transfer test and
report its observed flag count and the independence assumption.

### Screen and run a full arc

Run [the admission driver](full_arc.py) from this directory. Register
the sector and record its previous uses before running the fresh
comparison. The driver excludes sectors through 111 and the special
sector 1751. The dated cohort record establishes freshness beyond
those exclusions.
It first queries the calibrated Camera 1 CCD 4 observation in MAST
and records its coverage. On sufficient coverage, STScI's public S3
archive provides the file list and FITS header ranges. For complete
standard headers the range reads stop at the image data boundary.
The driver trusts the versioned archive key to identify the same
object throughout the run. It checks sector cards when present,
because some public SPOC files omit them. The frozen ranks select
144 headers and then 48 quality-zero frames. Selected frames must
have the registered cadence and midpoint span, a 2136 by 2078
native float32 image, unit scaling, zero offset and electrons/s.

```sh
PYTHON=${PYTHON:-python3}
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 timeout 180 \
    "$PYTHON" -I -B -W error full_arc.py 112 --out sector112-screen
```

Use a new output directory for each attempt. `admission.json` carries
the exact cutoffs, the MAST observation or its absence, and the S3
listing digest, sampled header keys and admitted frame timing when
available. Exit 3 marks an archive or header-support rejection.
Exit 1 marks a failed operation. Exit 0 completes the requested stage.
To run the score, repeat with a new output directory and `--score`.
The driver verifies the inputs again, writes the admission receipt,
then retrieves the admitted pixel strips. `products/` appears after
the cube, its receipt and `result.json` are complete. The score path
verifies the pinned imports, source archive and sector 58 donor
before acquiring candidate pixels. The result binds the admission
and records the driver, replay-source and shared-module identities.

For an expanded sector 111 diagnostic, pass `111 --expanded-111` in
place of `112`. It follows the same full-arc admission rule. The receipt
reports which old and new selections share a cadence, which shared
cadences use different processing versions, and which cadences are new
to the selected sample. Treat the result as an opened-sector diagnostic
even if the two 48-frame selections share few or zero cadences. The
same bank displacement spans a different angular rate on the longer arc.

MAST's observation dates provide the prescreen. S3 serves calibrated
bytes from STScI. The mission schedule provides a date to look for a
release. TESScut can discover a footprint. The Canadian Astronomy
Data Centre TAP index provides a second discovery query. Resolve a
calibrated observation's publisher identifier through its DataLink
service to recover the MAST FITS URL. On sector 88 product
`tess2025030231931-s0088-1-1-0285-s_ffic.fits`, MAST portal, MAST API,
and S3 range requests return identical bytes for the first 2,880-byte
header block and for image bytes 1000000 through 1004095. These routes
supply the same exposure.
[MAST observation API](https://mast.stsci.edu/api/v0/MastApiTutorial.html) ·
[STScI public S3 prefix listing](https://stpubdata.s3.amazonaws.com/?list-type=2&prefix=tess%2Fpublic%2Fffi%2Fs0112%2F&max-keys=1) ·
[CADC TAP](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus) ·
[Mission schedule](https://tess.mit.edu/observations/) ·
[TESScut](https://mast.stsci.edu/tesscut/)

## Verify and replay

From this directory, run `python3 -I -W error check.py`. The checker
reconstructs the four cutoff decisions from the 38 sector 111
injections and unplanted maxima. It checks denominators, cutoff and
competitor losses, and the independent binomial reference bounds in
the earlier matched comparisons and the short arc. It checks the
frozen receipt identities, the source difference between the full
and short arcs, and both archived detector cubes against their
manifests. The numerical replay below recomputes the archived scores
from pixels.

The [sector 111 result](sector111.json), [sector 111 manifest](s111.json),
and [sector 58 donor manifest](s058.json) retain the unrounded values.
The compressed calibration and test records keep their uncompressed
SHA-256 identities. The experiment and detector modules come from the
verified source archive. Shared imports come from a Git archive of the
pinned `gororoba_quantum` tree. This keeps local files in the checkout
out of the replay import path. The pixel replay uses Python 3.14.10,
NumPy 2.5.5, SciPy 1.18.1, and Astropy 8.0.3. Set `TESS_REPLAY_REPO`
to a checkout containing the pinned commit before running the commands.

```sh
set -eu
PYTHON=${PYTHON:-python3}
"$PYTHON" -I -W error check.py
record=$(pwd -P)
replay_dir=$(mktemp -d)
experiment_dir="$replay_dir/docs/evidence/tess-tglc-star-model"
replay_commit=c0c67d19546b1ff0da4256623c4c09baf8b2ae9f
git -C "$TESS_REPLAY_REPO" archive "$replay_commit" gororoba_quantum > "$replay_dir/shared.tar"
tar -xf "$replay_dir/shared.tar" -C "$replay_dir"
printf '%s  %s\n' 90a8ad476841cbc985e911f5f4eba3494e8594e205cbd1710d0d273c530bab48 \
    "$replay_dir/gororoba_quantum/parallel.py" | sha256sum -c -
mkdir -p "$experiment_dir/fresh" "$experiment_dir/donor" "$experiment_dir/prior"
unzip -q replay-sources.zip -d "$experiment_dir"
cp s111.json s111.npz "$experiment_dir/fresh/"
cp s058.json s058.npz "$experiment_dir/donor/"
for item in calibration200 test200; do
    gzip -cd "$item.json.gz" > "$experiment_dir/prior/$item.json"
done
cd "$experiment_dir"
PYTHONPATH="$replay_dir/gororoba_quantum" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
    "$PYTHON" -B -W error short_arc.py evaluate . prior donor
if cmp -s "$record/sector111.json" result.json; then
    printf '%s\n' 'Pixel replay matches the archived bytes.'
else
    "$PYTHON" -I -W error "$record/check.py" --compare-replay result.json
fi
```

The extraction preserves the reader's repository-relative import
layout. A different numerical library or CPU can change low
floating-point bits. The numerical comparison allows relative
tolerance `1e-12` and absolute tolerance `1e-13` for floating-point
values. It checks exact cutoffs, counts, and per-plant and per-sector
decisions separately.
