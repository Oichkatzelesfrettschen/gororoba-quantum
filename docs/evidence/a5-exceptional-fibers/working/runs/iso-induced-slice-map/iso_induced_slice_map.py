"""The linear map that the slice change induces between the two presentations of the fiber cone of Iso -> N+-.

The construction is that of "../w8-induced-slice-map/w8_induced_slice_map.py" (ledger row A5-724), itself the one of
A5-598 (E8-bar) and A5-644 (same-sign X), with the closure equations of Iso: the header frame's 17 selected
Pfaffians, restricted to the weight slice, are constant combinations of the 17 weight-slice generators modulo J + m I
over Q(i). The W8 module supplies the Singular stages, the record collection and the digest and log readers; this
module rebinds its source and cells to Iso and keeps its bytes.

The canonical Iso headers at the two basepoints share J and agree generator by generator up to a sign vector c
(header_signs, read from the canonical inputs at 32009 and 32029). A retained header relation file names its
generators in one convention: the 32009 and 32029 files in that of iso-np, the 32057 file in that of iso-nm (the
receipt-d2.json beside each file names its header input). The header ideal of a cell is the file, or its image under
y_j -> c_j y_j when the conventions differ.

--emit CELL CHAR ROOT [map|relations|high] writes a Singular script (CELL im for N- or ip for N+, CHAR 0 for Q(i));
--run writes and runs every script of the retained record in this directory: the six Q(i) scripts, then the six
reductions, the six at the other root of -1 and the six under the other sign convention, each stage through
parallel.ordered_map, and writes transport.json;
--verify reads the retained records, logs and digest list of this directory, runs no Singular, and exits nonzero on
any departure;
--self-test runs verify on copies of this directory in a temporary directory: fifteen tampered copies must fail and
two clean ones (the retained files, and the files with a __pycache__ directory) must pass.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
FIBERS = HERE.parents[2]
sys.path.insert(0, str(FIBERS.parent / "a5-kernel-attachments"))
sys.path.insert(0, str(HERE.parent / "w8-induced-slice-map"))

import w8_induced_slice_map as w8  # noqa: E402

base = w8.base
xmap = w8.xmap
SOURCE = "iso"
# Cell key -> the basepoint of its Iso incidence, and the canonical header convention of that basepoint.
CELLS = {"im": "N-", "ip": "N+"}
CONVENTION = {"im": "nm", "ip": "np"}
MODES = w8.MODES
ROOTS = w8.ROOTS
# The retained Iso header relation files under a5-exceptional-fibers/, with the convention of their generators.
HEADERS = {
    32009: ("working/distribute/out/a5-iso-d4/iso_p1/d2/relations-upto-d2.rel", "np"),
    32029: ("working/distribute/out/a5-p2-iso/iso_p2/d2/relations-upto-d2.rel", "np"),
    32057: ("third-prime/relations/iso-nm/d2/relations-upto-d2.rel", "nm"),
}
ENGINE = FIBERS / "replay" / "engine"
CANONICAL = {32009: "working/build/inputs/p32009-r10754", 32029: "working/build/inputs/p32029-r9115"}
SCHEMA = "a5-iso-induced-slice-map-v1"
KINDS = ("check", "control", "convention")
# The RESULT keys of each Singular stage log, in order; a key missing, repeated or added departs from the run.
LOG_KEYS = {
    "map": (
        "header_adjugate_identity",
        "weight_pivot_square",
        "weight_pivot_on_axis",
        "pivot_units_at_origin",
        "axis_unit",
        "germ_before",
        "component",
        "germ_after",
        "germ_inhomogeneous",
        "pfaffian_nonzero",
        "pfaffian_max_weight",
        "pfaffian_inhomogeneous",
        "generators",
        "selected",
        "generator_weights",
        "header_max_weight",
        "header_normal_forms_nonzero",
        "coefficient_split",
        "header_outside_span",
        "lift_residual",
        "lift_shape",
        "lift_determinant_nonzero",
        "control_nonmember_residual",
        "done",
    ),
    "relations": (
        "germ_before",
        "component",
        "germ_after",
        "germ_inhomogeneous",
        "pfaffian_nonzero",
        "pfaffian_max_weight",
        "pfaffian_inhomogeneous",
        "generators",
        "selected",
        "generator_weights",
        "products",
        "normal_forms",
        "relations",
        "done",
    ),
    "high": (
        "header_adjugate_identity",
        "weight_pivot_square",
        "weight_pivot_on_axis",
        "pivot_units_at_origin",
        "axis_unit",
        "germ_before",
        "component",
        "germ_after",
        "germ_inhomogeneous",
        "pfaffian_nonzero",
        "pfaffian_max_weight",
        "pfaffian_inhomogeneous",
        "generators",
        "selected",
        "generator_weights",
        "header_max_weight",
        "header_high_weight_outside",
        "done",
    ),
}
# Remainders (transported modulo header, header modulo transported) and the three controls of each reduction kind, the
# same on both cells and at all three primes.
REDUCTION_COUNTS = {
    "check": ((0, 0), (68, 68, 18, 53, 50, 50)),
    "control": ((53, 43), (68, 68, 53, 58, 66, 66)),
    "convention": ((53, 61), (68, 68, 58, 64, 63, 63)),
}


def _bind() -> None:
    """Point the W8 module's source, cells and directory at Iso; every worker re-runs this on import."""
    w8.SOURCE = SOURCE
    w8.CELLS = CELLS
    w8.HERE = HERE


_bind()


def _header(path: Path) -> tuple[int, list[str], list[str], list[str]]:
    """The ring prime, variables, J and G of a header file, as fiber_rank_v8.parse_header reads them."""
    text = path.read_text(encoding="utf-8").replace("\n", "")
    ring = re.search(r"ring r=(\d+),\(([^)]*)\)", text)
    j_text = re.search(r"ideal J=([^;]*);", text)
    g_text = re.search(r"ideal G=([^;]*);", text)
    if ring is None or j_text is None or g_text is None:
        raise RuntimeError(f"{path.name}: not a header")

    def split(body: str) -> list[str]:
        return [term for term in body.split(",") if term.strip()]

    return int(ring.group(1)), ring.group(2).split(","), split(j_text.group(1)), split(g_text.group(1))


def header_signs() -> list[int]:
    """c with G_nm[j] = c_j G_np[j] for the canonical Iso headers, equal at 32009 and 32029; J must agree up to sign."""
    sys.path.insert(0, str(ENGINE))
    import fiber_rank_v8 as eng

    found: list[list[int]] = []
    for prime, directory in CANONICAL.items():
        p_m, names, j_m, g_m = _header(FIBERS / directory / "iso-nm.sing")
        p_p, names_p, j_p, g_p = _header(FIBERS / directory / "iso-np.sing")
        base._require((p_m, p_p) == (prime, prime) and names == names_p, f"the canonical headers at {prime} differ")
        base._require(len(g_m) == len(g_p) == w8.counts("im")[0], f"the header at {prime} has another size")

        def ratio(left: str, right: str, names: list[str] = names, prime: int = prime) -> int:
            a, b = eng.parse_poly(left, names, prime), eng.parse_poly(right, names, prime)
            return 1 if a == b else -1 if a == {m: (-c) % prime for m, c in b.items()} else 0

        base._require(
            len(j_m) == len(j_p) and 0 not in [ratio(a, b) for a, b in zip(j_m, j_p, strict=True)],
            f"J differs at {prime}",
        )
        signs = [ratio(a, b) for a, b in zip(g_m, g_p, strict=True)]
        base._require(0 not in signs, f"a header generator at {prime} is not a signed image")
        found.append(signs)
    base._require(all(signs == found[0] for signs in found), "the canonical sign vectors disagree between primes")
    return found[0]


def cell_signs(cell: str, prime: int, wrong: bool = False) -> list[int]:
    """The sign map y_j -> s_j y_j that carries the header file at prime into the coordinates of cell; wrong applies
    the other convention, which the convention control must reject."""
    differ = CONVENTION[cell] != HEADERS[prime][1]
    if wrong:
        differ = not differ
    return header_signs() if differ else [1] * w8.counts(cell)[0]


def collect(cell: str, directory: Path | None = None) -> dict[str, Any]:
    here = HERE if directory is None else directory
    record = w8.collect(here / f"map-{cell}-qi.log", here / f"relations-{cell}-qi.log", cell)
    record["schema"] = SCHEMA
    return record


def check_script(record: dict[str, Any], prime: int, root: int, signs: list[int]) -> str:
    """The reduction of the Q(i) record at (prime, root) against the header file at prime under y_j -> s_j y_j."""
    import weight_slice_fiber_relations as ws

    cell = record["source"]
    generators, quadrics = w8.counts(cell)
    dimension, multiplicity = w8.cone(cell)
    base._require(pow(root, 2, prime) == prime - 1, "the root is not a square root of -1")
    base._require(len(signs) == generators and set(signs) <= {-1, 1}, "the sign map has another shape")
    polynomials = [
        "+".join(
            f"{base._reduce(coefficient, prime, root)}*y({key[0]})*y({key[1]})"
            for key, coefficient in ws.parse_relation(line)
        )
        for line in record["relations"]
    ]
    images = [
        "+".join(f"{base._reduce(entry, prime, root)}*y({column + 1})" for column, entry in enumerate(row))
        for row in record["map"]
    ]
    header = (FIBERS / HEADERS[prime][0]).read_text(encoding="utf-8").strip()
    if header.startswith("ideal"):
        header = header.split("=", 1)[1].rstrip().rstrip(";")
    transport = ",".join(f"{sign}*y({index + 1})" for index, sign in enumerate(signs))
    lines = [
        f"ring r={prime},(y(1..{generators})),dp; option(redSB);",
        "ideal KW=" + ",\n".join(polynomials) + ";",
        "ideal KH0=" + header.rstrip(",") + ";",
        f"map hs=r,{transport}; ideal KH=hs(KH0);",
        "map f=r," + ",\n".join(images) + ";",
        "ideal mx=maxideal(1); ideal img=f(mx); matrix Jf=jacob(img); poly dt=det(Jf);",
        "ideal fK=f(KW); ideal sF=std(fK); ideal sH=std(KH); ideal sW=std(KW);",
        "int a1=size(reduce(fK,sH)); int a2=size(reduce(KH,sF));",
        "int c1=size(reduce(KW,sH)); int c2=size(reduce(KH,sW));",
        "ideal img2=img; img2[1]=img2[1]+y(1); map g=r,img2; ideal gK=g(KW); ideal sG=std(gK);",
        "int d1=size(reduce(gK,sH)); int d2=size(reduce(KH,sG));",
        "ideal swp=mx; swp[1]=y(2); swp[2]=y(1); map sw=r,swp; ideal wK=sw(fK); ideal sS=std(wK);",
        "int s1=size(reduce(wK,sH)); int s2=size(reduce(KH,sS));",
        '"RESULT transported modulo header",a1,"header modulo transported",a2;',
        '"RESULT generators",size(minbase(fK)),"dim",dim(sF),"mult",mult(sF),"det nonzero",dt!=0;',
        '"RESULT header generators",size(minbase(KH)),"dim",dim(sH),"mult",mult(sH);',
        '"RESULT control identity",c1,c2,"control perturbed",d1,d2,"control header generators 1 and 2 swapped",s1,s2;',
        f"int good=(a1==0 and a2==0 and size(minbase(fK))=={quadrics} and dim(sF)=={dimension}"
        f" and mult(sF)=={multiplicity} and dt!=0 and (c1>0 or c2>0) and (d1>0 or d2>0) and (s1>0 or s2>0));",
        f'string hv="INDUCED VERDICT p {prime} root {root} ";',
        'if(good){hv+"PASS";}else{hv+"FAIL";}',
        '"EXIT 0"; quit;',
    ]
    return "\n".join(lines) + "\n"


def expected_reduction_log(kind: str, prime: int, root: int) -> list[str]:
    """The whole log of a reduction as the record states it; every line is required, in order and once."""
    (a1, a2), controls = REDUCTION_COUNTS[kind]
    generators, quadrics = w8.counts("im")
    dimension, multiplicity = w8.cone("im")
    c = controls
    return [
        f"RESULT transported modulo header {a1} header modulo transported {a2}",
        f"RESULT generators {quadrics} dim {dimension} mult {multiplicity} det nonzero 1",
        f"RESULT header generators {quadrics} dim {dimension} mult {multiplicity}",
        f"RESULT control identity {c[0]} {c[1]} control perturbed {c[2]} {c[3]}"
        f" control header generators 1 and 2 swapped {c[4]} {c[5]}",
        f"INDUCED VERDICT p {prime} root {root} {'PASS' if kind == 'check' else 'FAIL'}",
        "EXIT 0",
    ]


def key_problems(name: str, lines: list[str], mode: str) -> list[str]:
    keys = [line.split()[1] for line in lines if line.startswith("RESULT ") and len(line.split()) > 1]
    return [] if tuple(keys) == LOG_KEYS[mode] else [f"{name}: its RESULT lines differ from those of the stage"]


def map_problems(record: dict[str, Any]) -> list[str]:
    """The lift must be a nonzero-determinant matrix over Q(i), read from the record itself and not from a log line."""
    import sympy

    try:
        matrix = sympy.Matrix([[w8.gaussian(entry) for entry in row] for row in record["map"]])
    except (KeyError, TypeError, ValueError, sympy.SympifyError) as error:
        return [f"the map does not parse ({error})"]
    generators = w8.counts(record["source"])[0]
    if matrix.shape != (generators, generators):
        return [f"the map has shape {matrix.shape}"]
    return [] if sympy.expand(matrix.det(method="bareiss")) != 0 else ["the map is singular"]


def reductions() -> list[tuple[str, str, int, int]]:
    items = [("check", cell, prime, root) for cell in CELLS for prime, root in ROOTS]
    items += [("control", cell, prime, prime - root) for cell in CELLS for prime, root in ROOTS]
    return items + [("convention", cell, prime, root) for cell in CELLS for prime, root in ROOTS]


def reduction_script(kind: str, cell: str, prime: int, root: int, directory: Path | None = None) -> str:
    here = HERE if directory is None else directory
    record = json.loads((here / f"induced-{cell}.json").read_text(encoding="utf-8"))
    return check_script(record, prime, root, cell_signs(cell, prime, wrong=kind == "convention"))


def reduction_good(kind: str, prime: int, root: int, lines: list[str]) -> bool:
    """A check passes with zero remainders; a control at the other root and a convention control fail with nonzero
    remainders in both directions."""
    return xmap.reduction_good("check" if kind == "check" else "control", prime, root, lines)


def stage(item: tuple[str, str]) -> bool:
    return w8.stage(item)


def reduction(item: tuple[str, str, int, int]) -> bool:
    kind, cell, prime, root = item
    script = HERE / f"{kind}-{cell}-p{prime}-r{root}.sing"
    script.write_text(reduction_script(kind, cell, prime, root), encoding="utf-8")
    return reduction_good(kind, prime, root, xmap._singular(script))


def transport_identity(directory: Path | None = None) -> dict[str, Any]:
    """Whether G_ip = diag(r) G_im diag(c) for one sign vector r, and whether diag(r) carries every N- weight-slice
    quadric onto an N+ one up to sign (prediction P8). Returns the outcome; it decides nothing else."""
    import sympy
    import weight_slice_fiber_relations as ws

    here = HERE if directory is None else directory
    records = {cell: json.loads((here / f"induced-{cell}.json").read_text(encoding="utf-8")) for cell in CELLS}
    signs = header_signs()
    rows: list[int] = []
    for minus, plus in zip(records["im"]["map"], records["ip"]["map"], strict=True):
        ratios = {
            sympy.simplify(w8.gaussian(b) / (w8.gaussian(a) * signs[column]))
            for column, (a, b) in enumerate(zip(minus, plus, strict=True))
            if w8.gaussian(a) != 0 or w8.gaussian(b) != 0
        }
        if len(ratios) != 1 or not ratios <= {1, -1}:
            return {"holds": False, "reason": "G_ip is not a signed image of G_im under diag(c)"}
        rows.append(int(next(iter(ratios))))
    if len(set(records["im"]["relations"])) != len(set(records["ip"]["relations"])):
        return {"holds": False, "reason": "the two cells hold different numbers of quadrics", "rows": rows}

    def polynomial(line: str, scale: list[int] | None = None) -> frozenset[tuple[tuple[int, ...], Any]]:
        terms = {}
        for key, coefficient in ws.parse_relation(line):
            factor = 1 if scale is None else scale[key[0] - 1] * scale[key[1] - 1]
            terms[key] = sympy.nsimplify(w8.gaussian(coefficient) * factor)
        return frozenset(terms.items())

    plus = {polynomial(line) for line in records["ip"]["relations"]}
    for line in records["im"]["relations"]:
        image = polynomial(line, rows)
        if image not in plus and frozenset((k, -v) for k, v in image) not in plus:
            return {"holds": False, "reason": "diag(r) does not carry an N- quadric onto an N+ one", "rows": rows}
    return {"holds": True, "rows": rows, "header_signs": signs}


CONTROLS = w8.CONTROLS


def cell_problems(item: tuple[str, str]) -> list[str]:
    """The departures of one cell's Q(i) stages, record and lift; a worker of verify through parallel.ordered_map."""
    cell, directory = item
    here = Path(directory)
    generators, quadrics = w8.counts(cell)
    found: list[str] = []
    for mode in MODES:
        name = f"{mode}-{cell}-qi"
        if (here / f"{name}.sing").read_text(encoding="utf-8") != w8.emit(cell, 0, 0, mode):
            found.append(f"{name}.sing: differs from the regenerated script")
        lines = (here / f"{name}.log").read_text(encoding="utf-8").splitlines()
        found += w8.log_problems(f"{name}.log", lines, "RESULT done 1")
        found += key_problems(f"{name}.log", lines, mode)
    retained = (here / f"induced-{cell}.json").read_text(encoding="utf-8")
    try:
        record = collect(cell, here)
    except (RuntimeError, KeyError, IndexError, ValueError) as error:
        return [*found, f"induced-{cell}.json: its logs do not collect ({error})"]
    if retained != json.dumps(record, indent=1, sort_keys=True) + "\n":
        found.append(f"induced-{cell}.json: differs from the record collected from its logs")
    found += [
        f"induced-{cell}.json: {message}"
        for message in xmap.record_problems(record, generators, quadrics, w8.header_selected(cell))
    ]
    found += [f"induced-{cell}.json: {message}" for message in map_problems(record)]
    high = (here / f"high-{cell}-qi.log").read_text(encoding="utf-8").splitlines()
    outside = [line for line in high if line.startswith("RESULT header_high_weight_outside")]
    if outside != ["RESULT header_high_weight_outside 0"]:
        found.append(f"high-{cell}-qi.log: a high-weight part outside J + m I")
    return found


def verify(directory: Path | None = None) -> list[str]:
    """Every departure of the retained files of this directory from the finding; no Singular runs."""
    here = HERE if directory is None else directory
    found = w8.strict_digest_problems(here)
    generators, quadrics = w8.counts("im")
    dimension, multiplicity = w8.cone("im")
    base._require((generators, quadrics, dimension, multiplicity) == (*w8.counts("ip"), *w8.cone("ip")), "sizes differ")
    import weight_slice_fiber_relations as ws

    for problems in ws.parallel.ordered_map(cell_problems, [(cell, str(here)) for cell in CELLS], min_items=2):
        found += problems
    invariants = f"RESULT generators {quadrics} dim {dimension} mult {multiplicity} det nonzero 1"
    header = f"RESULT header generators {quadrics} dim {dimension} mult {multiplicity}"
    for kind, cell, prime, root in reductions():
        name = f"{kind}-{cell}-p{prime}-r{root}"
        try:
            script = reduction_script(kind, cell, prime, root, here)
        except (RuntimeError, KeyError, ValueError) as error:
            found.append(f"{name}.sing: not regenerated ({error})")
            continue
        if (here / f"{name}.sing").read_text(encoding="utf-8") != script:
            found.append(f"{name}.sing: differs from the regenerated script")
        lines = (here / f"{name}.log").read_text(encoding="utf-8").splitlines()
        found += w8.log_problems(f"{name}.log", lines, "EXIT 0")
        controls = [match for match in map(CONTROLS.match, lines) if match is not None]
        values = [int(value) for value in controls[0].groups()] if len(controls) == 1 else []
        if len(values) != 6 or 0 in (max(values[0:2]), max(values[2:4]), max(values[4:6])):
            found.append(f"{name}.log: a control left no remainder")
        if not reduction_good(kind, prime, root, lines) or (kind == "check" and not {invariants, header} <= set(lines)):
            found.append(f"{name}.log: not the {kind} the record states")
        if lines != expected_reduction_log(kind, prime, root):
            found.append(f"{name}.log: differs from the counts the record states")
    for kind, cell, prime, root in reductions():
        if cell != "im":
            continue
        names = [f"{kind}-{other}-p{prime}-r{root}" for other in CELLS]
        logs = [(here / f"{name}.log").read_bytes() for name in names]
        scripts = [(here / f"{name}.sing").read_bytes() for name in names]
        if logs[0] != logs[1] or scripts[0] == scripts[1]:
            found.append(f"{kind} at {prime}, root {root}: the logs of the two cells differ or their scripts agree")
    try:
        outcome = transport_identity(here)
    except (RuntimeError, KeyError, ValueError) as error:
        found.append(f"transport identity: {error}")
    else:
        if (here / "transport.json").read_text(encoding="utf-8") != json.dumps(outcome, indent=1) + "\n":
            found.append("transport.json: differs from the recomputed outcome")
        if outcome.get("holds") is not True:
            found.append(f"transport identity: does not hold ({outcome.get('reason')})")
    return found


def _rehash(directory: Path) -> None:
    w8._rehash(directory)


def _edit(directory: Path, name: str, change: Any) -> None:
    path = directory / name
    path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8")
    _rehash(directory)


def _record_value(text: str) -> str:
    record = json.loads(text)
    record["values"]["lift_residual"] = ["999"]
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def _zero_control(text: str) -> str:
    return re.sub(r"RESULT control identity \d+ \d+", "RESULT control identity 0 0", text, count=1)


def _mutate(name: str, directory: Path) -> None:
    import shutil

    if name == "a __pycache__ directory":
        (directory / "__pycache__").mkdir()
    elif name == "a repeated digest line":
        text = (directory / "sha256.txt").read_text(encoding="utf-8")
        (directory / "sha256.txt").write_text("0" * 64 + "  README.md\n" + text, encoding="utf-8")
    elif name == "a subdirectory":
        (directory / "sub").mkdir()
    elif name == "a record value":
        _edit(directory, "induced-im.json", _record_value)
    elif name == "a replaced map log":
        _edit(directory, "map-im-qi.log", lambda _text: "? error\nTAMPERED\n")
    elif name == "the N- check in place of the N+ one":
        shutil.copy(directory / "check-im-p32009-r10754.sing", directory / "check-ip-p32009-r10754.sing")
        _rehash(directory)
    elif name == "a check log in place of its convention control":
        shutil.copy(directory / "check-im-p32057-r8059.log", directory / "convention-im-p32057-r8059.log")
        _rehash(directory)
    elif name == "a zeroed control":
        _edit(directory, "check-im-p32009-r10754.log", _zero_control)
    elif name == "an error line in the high log":
        _edit(directory, "high-im-qi.log", lambda text: "? error\n" + text)
    elif name == "a drifted transport outcome":
        _edit(directory, "transport.json", lambda text: text.replace('"holds": true', '"holds": false', 1))
    elif name == "a zero map, recollected, its scripts and transport regenerated":
        _edit(
            directory,
            "map-im-qi.log",
            lambda text: re.sub(r"^MAPROW .*$", "MAPROW " + " ".join(["0"] * 17), text, flags=re.MULTILINE),
        )
        record = collect("im", directory)
        (directory / "induced-im.json").write_text(
            json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
        for kind, cell, prime, root in reductions():
            if cell == "im":
                script = reduction_script(kind, cell, prime, root, directory)
                (directory / f"{kind}-{cell}-p{prime}-r{root}.sing").write_text(script, encoding="utf-8")
        outcome = transport_identity(directory)
        (directory / "transport.json").write_text(json.dumps(outcome, indent=1) + "\n", encoding="utf-8")
        _rehash(directory)
    elif name == "a contradictory high log":
        _edit(directory, "high-im-qi.log", lambda text: "RESULT header_high_weight_outside 17\n" + text)
    elif name == "a prepended FAIL verdict":
        _edit(directory, "check-im-p32009-r10754.log", lambda text: "INDUCED VERDICT p 32009 root 10754 FAIL\n" + text)
    elif name == "a convention log with its invariants stripped":
        _edit(
            directory,
            "convention-im-p32057-r8059.log",
            lambda text: text.replace(
                "generators 68 dim 5 mult 23 det nonzero 1", "generators 0 dim 0 mult 0 det nonzero 0"
            ),
        )
    elif name == "a control zero in one direction":
        _edit(directory, "check-im-p32009-r10754.log", lambda text: text.replace("identity 68 68", "identity 0 68"))
    elif name == "a drifted sign vector":
        flipped = header_signs()
        globals()["header_signs"] = lambda: [-flipped[0], *flipped[1:]]
    else:
        base._require(name == "none", f"unknown control {name}")


SELF_TEST_CASES: tuple[tuple[str, bool], ...] = (
    ("none", True),
    ("a __pycache__ directory", True),
    ("a repeated digest line", False),
    ("a subdirectory", False),
    ("a record value", False),
    ("a replaced map log", False),
    ("the N- check in place of the N+ one", False),
    ("a check log in place of its convention control", False),
    ("a zeroed control", False),
    ("an error line in the high log", False),
    ("a drifted transport outcome", False),
    ("a zero map, recollected, its scripts and transport regenerated", False),
    ("a contradictory high log", False),
    ("a prepended FAIL verdict", False),
    ("a convention log with its invariants stripped", False),
    ("a control zero in one direction", False),
    ("a drifted sign vector", False),
)
"""Each control: its name and whether verify must pass on the copy it builds."""


def self_test_case(item: tuple[str, bool, str]) -> bool:
    """One control in its own worker on a fresh copy of the retained directory."""
    import shutil
    import tempfile

    name, clean, source = item
    signs = globals()["header_signs"]
    try:
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / "copy"
            shutil.copytree(source, copy, ignore=shutil.ignore_patterns("__pycache__"))
            _mutate(name, copy)
            return (verify(copy) == []) == clean
    finally:
        # The sign-vector control rebinds header_signs; a reused worker reads the canonical one again.
        globals()["header_signs"] = signs


def self_test() -> int:
    import weight_slice_fiber_relations as ws

    items = [(name, clean, str(HERE)) for name, clean in SELF_TEST_CASES]
    results = ws.parallel.ordered_map(self_test_case, items, min_items=2)
    failed = [name for (name, _clean, _source), good in zip(items, results, strict=True) if not good]
    base._require(failed == [], f"controls that did not behave as named: {failed}")
    print(f"self-test: {len(items)} controls passed")
    return 0


def run() -> int:
    import weight_slice_fiber_relations as ws

    stages = [(cell, mode) for cell in CELLS for mode in MODES]
    done = ws.parallel.ordered_map(stage, stages, min_items=1)
    failed: list[tuple[Any, ...]] = [item for item, good in zip(stages, done, strict=True) if not good]
    for cell in CELLS:
        record = collect(cell)
        (HERE / f"induced-{cell}.json").write_text(
            json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
        print("COLLECT", cell, "PASS" if record["pass"] else f"FAIL {record['problems']}")
        if not record["pass"]:
            failed.append((cell, "collect"))
    if not failed:
        items = reductions()
        results = ws.parallel.ordered_map(reduction, items, min_items=1)
        for item, good in zip(items, results, strict=True):
            print("REDUCTION", *item, "as stated" if good else "NOT as stated")
            if not good:
                failed.append(item)
        outcome = transport_identity()
        (HERE / "transport.json").write_text(json.dumps(outcome, indent=1) + "\n", encoding="utf-8")
        print("TRANSPORT", outcome["holds"], outcome.get("reason", ""))
        if outcome["holds"] is not True:
            failed.append(("transport", "P8"))
    for item in failed:
        print("FAILED", *item, file=sys.stderr)
    print("run_iso_induced:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


def main() -> None:
    arguments = sys.argv[1:]
    if arguments == ["--run"]:
        raise SystemExit(run())
    if arguments == ["--self-test"]:
        raise SystemExit(self_test())
    if arguments == ["--verify"]:
        found = verify()
        for line in found:
            print("PROBLEM", line, file=sys.stderr)
        print("verify_iso_induced:", "FAIL" if found else "PASS")
        raise SystemExit(1 if found else 0)
    if arguments[:1] == ["--emit"] and len(arguments) >= 4 and arguments[1] in CELLS:
        mode = arguments[4] if len(arguments) > 4 else "map"
        sys.stdout.write(w8.emit(arguments[1], int(arguments[2]), int(arguments[3]), mode))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
