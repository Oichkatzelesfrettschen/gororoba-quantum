# Replaying the sky measurements

Use the [pinned Python environment](../../../PYTHON.md) and the
[Python library guide](../../../runbooks/python-style-and-libraries.md).
The [direct import register](imports.tsv) gives each file, module,
distribution, version and selected symbol. [Its generator](imports.py)
walks syntax trees without executing the science modules and reads
installed metadata. Repository imports resolve from the same checkout.
This evidence directory adds no new dependency to the pinned stack.
The register covers direct imports here, excluding transitive loads.

## Input receipts

Set X, S and TABLE to the absolute archive paths in the
[detector replay](../detector-controls/RESULT.md#replay). Set RAW to
the absolute directory matching [the additional files](inputs.sha256).
Keep the archives read-only. The original bytes matter because live
catalogs and service headers change.

- The Harvard VizieR mirror supplies center.tsv from I/355/gaiadr3
  via asu-tsv at (83.677262, +34.850882) degrees, radius two degrees,
  Gmag 8..14, limit 100000. Select Source, RA_ICRS, DE_ICRS, pmRA,
  pmDE, Gmag, RUWE, Plx and BP-RP in order. Earlier incomplete mirror
  and queue-limited queries supply no data here.
- The Minor Planet Center supplies MPCORB.DAT.gz and the ObsCodes.html
  list saved as codes.html. JPL Horizons uses DES for each designation,
  center 500@-95, JD UTC, decimal angles, extra precision, CSV and
  quantities 1 and 36 every three hours from November 27 to December 26,
  2019. Preserve the JSON response envelope.
- IRSA IBE ztf/products/sci supplies the four inventories below.
  The input register names all twelve difference images and their PSFs
  under ztf. Serial retries recover files after concurrent requests
  return HTTP 503. The query windows limit coverage.

| Inventory | Center in degrees | SIZE | JD range, upper endpoint excluded |
|---|---|---:|---|
| dec | 90.86641, 39.19217 | 0.36 | 2461019.5 to 2461029.5 |
| jan | 89.92751, 39.13970 | 1.2 | 2461040.5 to 2461070.5 |
| spring | 89.16, 38.79 | 0.94 | 2461076.5 to 2461146.5 |
| fall | 94.06, 38.50 | 1.4 | 2461260.5 to 2461370.5 |

~~~sh
PYTHON=${PYTHON:-python3}
E=docs/evidence/tess-tglc-star-model/sky-anchors
export X S TABLE RAW PYTHON
sh "$E/replay.sh"
~~~

[The driver](replay.sh) verifies archive digests and writes to a fresh
temporary directory. It checks the generated inventory and the
[fixed outputs](outputs.sha256), including the full tracks.tsv.
It also produces extended.npz with the common time array and one
two-coordinate path per body. Timing samples and container bytes
stay outside the byte comparison. The sign check compares numerical
values on every run. The reference replay takes 58.9 seconds on
Linux under WSL with a 2 GiB limit and a 640-second timeout.

## Cost by file

[The scoped profile](profile.env) sets the static TLS reserve before
startup, two Python workers, one thread for each native pool and one
Qiskit process. Run stages sequentially to bound peak memory. The
individual wall times below are development measurements with imports,
before the final baseline and integrity checks. They measure one run
on that system and do not establish a speedup.

| File | Seconds | Cost and control |
|---|---:|---|
| [core.py](core.py) | 2.148 | Map just two image slices, index neighbors with SciPy trees and solve batches of six-column normal equations. |
| [arcs.py](arcs.py) | 4.013 | Reuse Astropy observer arrays across cuts. Scale columns of the three-point Jacobian and cap SciPy at 200 evaluations per fit. |
| [depth.py](depth.py) | 4.041 | Map three cubes over two workers. Slice each cube once and reflect by reversed array views. |
| [census.py](census.py) | 45.074 | Stream 20,000-row blocks in groups of eight. Factor repeated dates and rotate orbital bases once. Restrict the expensive sky projection to the cone. |
| [refine.py](refine.py) | 1.327 | Interpolate arrays onto one common time grid. Check identities, uncertainty and simultaneous self-match. |
| [visits.py](visits.py) | 3.746 | Filter each exposure once. Reuse sufficient statistics for displaced tracks and night omissions. |
| [signs.py](signs.py) | 1.001 | Separate simulator startup and circuit construction from the warm kernel comparison. |

## Offline Qiskit check

For 16 normalized real vectors x, load xᵢ at basis index 2^(8−i).
After nine Hadamards, amplitude j times sqrt(512) equals the sum of
xᵢ times (−1) raised to bit 8−i of j. This checks sign order and
the existing maximum reduction. The CPU simulator uses double
precision statevectors, one shot worker, one state save, and no
measurement, routing or random inputs. Set the Aer experiment and
thread limits to one or two. A limit need not equal actual concurrency.

[Five warm rounds](signs.json) alternate order after warmup. Median
serial calls take 6.377 ms. One batch takes 3.668 ms at one thread
and 3.693 ms at two. The small difference between batches falls
within run variation. Multiplying a precomputed sign matrix takes
0.00402 ms. These kernel times exclude sign-table and circuit
construction. All 8,192 amplitudes agree within 1.38e-15, while
reversing bit order gives maximum error 5.527. Keep the NumPy
reduction for the sky search. The circuit verifies arithmetic only.

A second batch loads all 273 [observed columns](night_blocks.json)
after normalization and restores their norms after simulation.
The largest discrepancy across 139,776 values is 3.59e-15.
Both calculations give inclusive counts 3 and 13. Recheck the saved
columns alone without the raw images from the repository root.

~~~sh
PYTHON=${PYTHON:-python3}
export PYTHONPATH="$PWD/gororoba_quantum:$PWD"
cd docs/evidence/tess-tglc-star-model/sky-anchors
. ./profile.env
"$PYTHON" -W error signs.py
~~~
