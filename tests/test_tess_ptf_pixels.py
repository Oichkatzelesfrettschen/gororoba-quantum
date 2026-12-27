"""PTF detector support and signed aperture controls without external archives."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/tess-tglc-star-model/survey-response"))
import ptf_pixels as ptf  # noqa: E402


def test_ptf_aperture_and_mask():
    xy = np.array([(20 * i + 10, 20 * j + 10) for i in range(11) for j in range(10)])
    data = np.zeros((201, 221))
    data[xy[:, 1], xy[:, 0]] = np.arange(len(xy)) - 50
    mask = np.zeros_like(data, dtype=int)
    result, scores = ptf.photometry(data, mask, xy)
    np.testing.assert_equal(result["flux_dn"], -50.0)
    np.testing.assert_equal(result["controls"], 109)
    np.testing.assert_equal(int(np.argmin(scores)), 0)
    mask[10, 10] = 4096
    report, missing = ptf.photometry(data, mask, xy)
    np.testing.assert_equal(report["complete_aperture"], False)
    if missing is not None:
        raise AssertionError("masked target has a score")
    with pytest.raises(ValueError, match="mask"):
        ptf.photometry(data, mask[1:], xy)


def test_no_control_or_incomplete_detector_support():
    data = np.zeros((21, 21))
    xy = np.array([[2.0, 10.0], [10.0, 10.0]])
    result, missing = ptf.photometry(data, np.zeros_like(data, dtype=int), xy)
    np.testing.assert_equal(result["complete_aperture"], False)
    np.testing.assert_equal(result["controls"], 1)
    if missing is not None:
        raise AssertionError("incomplete aperture has a score")


def test_ptf_exposure_identity():
    row = dict(ccdid=1, mjd_utc=56710.125)
    header = dict(CCDID="1", FILTER="R", OBSMJD=row["mjd_utc"], EXPTIME=60, BUNIT="DN")
    ptf.check_identity(header, row)
    for bad in (dict(CCDID="2"), dict(OBSMJD=56710.25), dict(FILTER="g"), dict(EXPTIME=0)):
        with pytest.raises(ValueError, match="exposure"):
            ptf.check_identity(header | bad, row)
