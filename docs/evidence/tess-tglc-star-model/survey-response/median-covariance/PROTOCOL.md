# Frozen TESS median covariance trial on the next unopened sector

Public archive prefix probes show sector 111 available and sectors
112–114 absent. Register sector 111 before the archive pixel read.
Use Camera 1 CCD 4, raw detector row 1536 and the four previously
registered column origins 896, 1184, 1472, 1760. Use the existing
archive reader, its 144 header sample, 48 distinct quality-zero
selection, an exposure span between 199 and 201 seconds for every
sample and a selected midpoint arc of at least 20 days. Refuse
a missing or incomplete group. The availability scan fixes the
cohort at one sector and supplies no detector pixels.

Freeze the previous 200-second median trial source, the sector 58
donor and its finite-response experiment. Use the prior calibration
cutoffs unchanged: median 7.36104626388964; finite diagonal
9.789415122458252; finite covariance at nominal rank
7.539290626135937. Test a fourth decision on exactly the same
covariance scores using a cutoff of 8.036912423952945. This is
the larger cutoff chosen on the earlier opened 200-second group.
Treat it as the primary covariance operating point prospectively.
The smaller cutoff remains a separately reported nominal-rank
diagnostic. Neither cutoff is re-estimated from sector 111.

For each score lane use 8,192 moving trials across four equal
tiles, 48 exposures, all prior source shapes and amplitudes.
Record 12 source placements per faint group, one each at 26 and
100 e-/s and the unplanted sector maximum. A localized candidate
needs a score strictly above the frozen cut and a winning path
within two pixels RMS of the planted path. Predict that the
higher-cut covariance decision increases 10.4 e-/s recovery over
both median and finite diagonal without adding an unplanted
sector flag. Equal or lower recovery or an added flag refutes the
prediction on this one-sector pilot. The placements share images
and cannot supply an independent-sector population estimate.
Report the known 10-minute result separately without adopting
the full covariance model for those groups.

Use the existing 1 GiB workstation scope, 16 HTTP transfers,
two scoring workers, one thread per native library, and a
180-second cap per launch. Prior public archive visits and
replays complete inside those limits. Verify the frozen prior
files and cross-check all decisions before publishing aggregate
results. Preserve the source and metadata with the receipt.
