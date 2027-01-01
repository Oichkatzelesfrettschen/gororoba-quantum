"""Kaggle CPU session of CASE.md: the period sets of the pulsars read before, as a control, then of the unread ones."""

import hashlib
import json
import os
import subprocess
import urllib.request
from pathlib import Path

COMMIT = "75cf5dcdd1f28371dee07b0eadc7fa0285b2ab8e"
REPOSITORY = "https://github.com/Oichkatzelesfrettschen/gororoba-quantum.git"
RELEASE = "NANOGrav15yr_PulsarTiming_v2.1.0"
URL = f"https://zenodo.org/records/16051178/files/{RELEASE}.tar.gz?download=1"
SHA256 = "91476bf20d4c8baa9f5ad39c6e114b581478a5a7e269876489cafc8f62c5708f"
OUT, TMP = Path("/kaggle/working"), Path("/kaggle/temp")


def run(*command: str, **more: object) -> None:
    print("+", *command, flush=True)
    subprocess.run(command, check=True, **more)  # type: ignore[call-overload]


def main() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    os.chdir(TMP)
    run("git", "clone", "-q", "--filter=blob:none", "--no-checkout", REPOSITORY, "code")
    run("git", "-C", "code", "sparse-checkout", "set", "gororoba_quantum", "docs/evidence/spectra-arrival-times")
    run("git", "-C", "code", "checkout", "-q", COMMIT)
    archive = TMP / "release.tar.gz"
    urllib.request.urlretrieve(URL, archive)  # noqa: S310
    with archive.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != SHA256:
        raise SystemExit(f"release digest {digest}")
    run("tar", "xzf", str(archive), "--wildcards", "*/narrowband/*")
    (release,) = [p.parent for p in TMP.glob("*/narrowband")]
    run("pip", "install", "-q", "uv")
    run("uv", "venv", "-q", "-p", "3.14", "v")
    run("uv", "pip", "install", "-q", "--python", "v/bin/python", "pint-pulsar==1.1.8", "numpy==2.6.0", "scipy==1.18.1")
    with (OUT / "versions.txt").open("w") as f:
        run("uv", "pip", "freeze", "--python", "v/bin/python", stdout=f)
        f.write(Path("/proc/cpuinfo").read_text().split("\n\n")[0])
    folder = Path("code/docs/evidence/spectra-arrival-times")
    environment = {**os.environ, "GOROROBA_WORKERS": "3"}
    for name in ("read", "fresh"):
        command = ["v/bin/python", "-W", "ignore", str(folder / "period_sets.py"), str(release), "--set", name]
        run(*command, "--trials", "200", "--out", str(OUT / f"{name}.json"), env=environment)
        if name == "read":
            first, now = (
                {r["pulsar"]: r for r in json.loads(p.read_text())["pulsars"]}
                for p in (folder / "period-sets-reference.json", OUT / "read.json")
            )
            for key, row in first.items():
                for kind, count in (
                    ("random", "named"),
                    ("random", "named_right"),
                    ("300_d", "named"),
                    ("300_d", "named_right"),
                ):
                    if abs(row[kind][count] - now[key][kind][count]) > 1:
                        raise SystemExit(f"control: {key} {kind} {count} {row[kind][count]} {now[key][kind][count]}")
            print("CONTROL holds", flush=True)
    print("ALLDONE", flush=True)


if __name__ == "__main__":
    main()
