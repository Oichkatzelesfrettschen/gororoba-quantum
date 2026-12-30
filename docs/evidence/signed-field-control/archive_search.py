"""Search public archives for integral-field spectra of the galaxies whose H-alpha is too shallow.

    archive_search.py --drpall FILE --out archive-search.json
    archive_search.py --retry --out archive-search.json          asks again what failed, with its control

Each archive is asked for every target, and for a control position it is known to cover. An archive counts as searched
for a target when the target's query and the control's query both succeed and the control returns rows; a failed
query is a failed query and never an empty result. The targets' positions are those of the MaNGA map headers.
"""

import argparse
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TARGETS = {
    "10213-6102": ("1-72572", 122.675142, 42.277848),
    "10215-6101": ("1-153713", 123.253442, 36.533004),
    "10217-1902": ("1-458676", 118.699365, 14.665422),
}
RADIUS_DEG = 0.02
SMOKA = "https://smoka.nao.ac.jp/fssearch"
CADC = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync"
ESO = "https://archive.eso.org/tap_obs/sync"
KOA = "https://koa.ipac.caltech.edu/TAP/sync"
ING = "http://casu.ast.cam.ac.uk/casuadc/ingarch/displayResults"
MAST = "https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync"
Query = Callable[[float, float], tuple[str, dict[str, Any]]]
Count = Callable[[str], dict[str, int]]


def tap(url: str, where: str, **extra: str) -> tuple[str, dict[str, Any]]:
    return url, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": where, **extra}


def csv_counts(text: str) -> dict[str, int]:
    """Rows of a grouped CSV answer, label to count; raises when the answer is no CSV."""
    lines = [line for line in text.strip().splitlines() if line]
    if not lines or not lines[0].lower().rstrip().endswith("n"):
        raise ValueError("the answer is not the grouped table: " + text[:200])
    return {line.rsplit(",", 1)[0]: int(float(line.rsplit(",", 1)[1])) for line in lines[1:]}


def votable_counts(text: str) -> dict[str, int]:
    if 'value="OK"' not in text:
        raise ValueError("the answer reports no OK status")
    rows = re.findall(r"<TR>(.*?)</TR>", text, re.S)
    cells = [re.findall(r"<TD>(.*?)</TD>", row, re.S) for row in rows]
    return {",".join(c[:-1]): int(c[-1]) for c in cells}


def smoka_counts(text: str) -> dict[str, int]:
    """Frames by instrument prefix: KOOLS-IFU, Kyoto 3DII, FOCAS and PFS identifiers open with it."""
    if "No matching frame" in text:
        return {}
    if "FRAMEID" not in text:
        raise ValueError("the answer is no frame table")
    found: dict[str, int] = {}
    for prefix in re.findall(r"^\s*(KIF|K3D|FCS|PFS)[A-Z]?\d+", re.sub(r"<[^>]+>", "", text), re.M):
        found[prefix] = found.get(prefix, 0) + 1
    return found


def eso(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
    # The spatial functions of dbo.raw fail on the server, so the cone is a box in ra and dec.
    from math import cos, radians

    half = RADIUS_DEG / cos(radians(dec))
    return tap(
        ESO,
        "select instrument, count(*) as n from dbo.raw where instrument in "
        "('MUSE','SINFONI','KMOS','VIMOS','GIRAFFE','FLAMES','ERIS','XSHOOTER') "
        f"and ra between {ra - half:.6f} and {ra + half:.6f} "
        f"and dec between {dec - RADIUS_DEG:.6f} and {dec + RADIUS_DEG:.6f} group by instrument",
    )


def cadc(collection: str, instruments: str) -> Query:
    def query(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
        return tap(
            CADC,
            "select o.instrument_name, count(*) as n from caom2.Observation o join caom2.Plane p on o.obsID = p.obsID "
            f"where o.collection = '{collection}' and o.instrument_name in ({instruments}) and 1 = "
            f"intersects(p.position_bounds, circle('ICRS', {ra}, {dec}, {RADIUS_DEG})) group by o.instrument_name",
        )

    return query


def koa(table: str) -> Query:
    def query(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
        return tap(
            KOA,
            f"select count(*) as n from {table} where contains(point('J2000', ra, dec), "
            f"circle('J2000', {ra}, {dec}, {RADIUS_DEG})) = 1",
            format="csv",
        )

    return query


def koa_counts(text: str) -> dict[str, int]:
    lines = text.split()
    if len(lines) != 2 or not lines[1].isdigit():
        raise ValueError("the answer is not one count: " + text[:200])
    return {"frames": int(lines[1])} if int(lines[1]) else {}


def mast(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
    return tap(
        MAST,
        "select obs_collection, instrument_name, count(*) as n from ivoa.obscore where dataproduct_type = 'cube' and "
        f"1 = contains(point('ICRS', s_ra, s_dec), circle('ICRS', {ra}, {dec}, {RADIUS_DEG})) "
        "group by obs_collection, instrument_name",
    )


def smoka(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
    return SMOKA, {
        "object": "",
        "resolver": "NONE",
        "coordsys": "Equatorial",
        "equinox": "J2000",
        "RadOrRec": "radius",
        "longitudeC": ra,
        "latitudeC": dec,
        "radius": 60 * RADIUS_DEG,
        "instruments": ["KIF", "K3D", "FCS", "PFS"],
        "obs_mod": ["IMAG", "SPEC", "IPOL"],
        "data_typ": ["OBJECT"],
        "obs_cat": ["Science Observation", "Engineering Observation"],
        "dispcol": ["FRAMEID", "DATE_OBS", "OBS_MODE", "OBJECT", "EXPTIME"],
        "orderby": ["FRAMEID", "FRAMEID"],
        "asciitable": "Ascii",
        "frameorshot": "Frame",
        "wcs": 0,
        "request": 0,
        "from": 0,
        "diff": 1000,
        "output_equinox": "J2000",
        "action": "Search",
    }


def ing(ra: float, dec: float) -> tuple[str, dict[str, Any]]:
    from astropy.coordinates import SkyCoord

    place = SkyCoord(ra, dec, unit="deg").to_string("hmsdms", sep=" ", precision=2)
    empty = dict.fromkeys(("objname", "nightobs", "instrument", "waveband", "pattref", "runno"), "")
    return ING, {**empty, "coordinates": place, "radius": 60 * RADIUS_DEG, "telescope": "WHT"}


def ing_counts(text: str) -> dict[str, int]:
    """Frames of the integral-field instruments; an answer cut at 1,000 rows is refused."""
    total = re.search(r"Your query returned (\d+) results", text)
    if total is None or int(total[1]) > 1000:
        raise ValueError("the answer gives no complete table")
    found: dict[str, int] = {}
    for name in re.findall(r"WHT/[^<]*?(SAURON|INTEGRAL|OASIS|WEAVE|LIFU)", text):
        found[name] = found.get(name, 0) + 1
    return found


# Archive: its query, the reader of its answer and a control position it covers.
ARCHIVES: dict[str, tuple[Query, Count, tuple[float, float]]] = {
    "ESO raw (MUSE, SINFONI, KMOS, VIMOS, FLAMES, ERIS, X-shooter)": (eso, csv_counts, (53.401548, -36.140402)),
    "CADC Gemini (GMOS, NIFS, GNIRS)": (
        cadc("GEMINI", "'GMOS-N','GMOS-S','NIFS','GNIRS'"),
        csv_counts,
        (182.635745, 39.405849),
    ),
    "CADC CFHT (SITELLE, OASIS, TIGER)": (
        cadc("CFHT", "'SITELLE','OASIS','TIGER'"),
        csv_counts,
        (24.173946, 15.783641),
    ),
    "KOA KCWI": (koa("koa_kcwi"), koa_counts, (148.968458, 69.679703)),
    "KOA OSIRIS": (koa("koa_osiris"), koa_counts, (266.416817, -29.007825)),
    "MAST cubes (all collections)": (mast, votable_counts, (122.675142, 42.277848)),
    "ING WHT (SAURON, INTEGRAL, OASIS, WEAVE)": (ing, ing_counts, (184.877500, 14.877700)),
    "SMOKA (KOOLS-IFU, Kyoto 3DII, FOCAS, PFS)": (smoka, smoka_counts, (182.635745, 39.405849)),
}
NOT_SEARCHED = {
    "Gemini archive": "refuses this address range without a login; its holdings are read through CADC instead",
    "Calar Alto archive (PMAS, PPak)": "its form answers every scripted query with the empty form",
    "CDS SIMBAD and VizieR": "answer 404 to every query of the day",
    "GTC archive (MEGARA)": "its search form answers with a server error",
}


def ask(query: Query, count: Count, ra: float, dec: float, attempts: int = 3) -> dict[str, Any]:
    """One query with its answer; a gateway that times out is asked again."""
    for _ in range(attempts):
        found = ask_once(query, count, ra, dec)
        if found["status"] == "read":
            break
    return found


def ask_once(query: Query, count: Count, ra: float, dec: float) -> dict[str, Any]:
    url, fields = query(ra, dec)
    out: dict[str, Any] = {"utc": datetime.now(UTC).isoformat(timespec="seconds"), "url": url, "fields": fields}
    body = urllib.parse.urlencode(fields, doseq=True).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body), timeout=150) as answer:  # noqa: S310
            text = answer.read().decode(errors="replace")
        found = count(text)
    except (OSError, ValueError) as error:
        return {**out, "status": "failed", "error": str(error)[:200]}
    return {**out, "status": "read", "rows": sum(found.values()), "by_instrument": found}


def visits(drpall: Path) -> dict[str, list[dict[str, Any]]]:
    """Every MaNGA observation of each target's MaNGA-ID: a second plate would add depth."""
    from astropy.table import Table

    table = Table.read(drpall, hdu="MANGA")
    ids = [str(v).strip() for v in table["mangaid"]]
    return {
        name: [
            {"plateifu": str(row["plateifu"]).strip(), "exposure_s": float(row["exptime"]), "z": float(row["nsa_z"])}
            for row, found in zip(table, ids, strict=True)
            if found == manga_id
        ]
        for name, (manga_id, _, _) in TARGETS.items()
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drpall", type=Path)
    parser.add_argument("--retry", action="store_true")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.retry:
        record = json.loads(args.out.read_text())
        record["not_searched"] = NOT_SEARCHED
        for name, (query, count, control) in ARCHIVES.items():
            held = record["archives"].setdefault(name, {"searched": dict.fromkeys(TARGETS, False)})
            for target in [t for t, done in held["searched"].items() if not done]:
                known, answer = ask(query, count, *control), ask(query, count, *TARGETS[target][1:])
                valid = known["status"] == answer["status"] == "read" and known["rows"] > 0
                held.setdefault("retries", {})[target] = {"control": known, "answer": answer}
                held["searched"][target] = valid
                print(
                    name,
                    target,
                    known.get("rows", known.get("error")),
                    answer.get("by_instrument", answer.get("error")),
                )
        args.out.write_text(json.dumps(record, indent=1) + "\n")
        return
    if args.drpall is None:
        parser.error("--drpall is needed for a full search")
    archives = {}
    for name, (query, count, control) in ARCHIVES.items():
        known = ask(query, count, *control)
        answers = {target: ask(query, count, ra, dec) for target, (_, ra, dec) in TARGETS.items()}
        valid = known["status"] == "read" and known["rows"] > 0
        searched = {t: valid and a["status"] == "read" for t, a in answers.items()}
        archives[name] = {"control": known, "answers": answers, "searched": searched}
        print(
            name,
            "control",
            known.get("rows", known.get("error")),
            {t: a.get("rows", a.get("error")) for t, a in answers.items()},
        )
    record = {
        "radius_deg": RADIUS_DEG,
        "manga_visits": visits(args.drpall),
        "archives": archives,
        "not_searched": NOT_SEARCHED,
    }
    args.out.write_text(json.dumps(record, indent=1) + "\n")


if __name__ == "__main__":
    main()
