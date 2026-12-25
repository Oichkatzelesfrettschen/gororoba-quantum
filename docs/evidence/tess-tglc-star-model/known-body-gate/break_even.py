"""When do further sectors deepen a blind search?

A family of N independent orbits per candidate raises the threshold T1 of one sector to T3 with N Q(T3) = Q(T1), Q the
Gaussian tail. Sectors of scores z_1, z_2, ... on one body raise its score by g = sqrt(sum z_k^2) / z_1. The depth
gained is 2.5 log10(g T1 / T3) mag, and it is positive while N < Q(T1) / Q(g T1).

Usage: break_even.py (prints the table of RESULT.md)
"""

import csv
import math
from pathlib import Path

from scipy.optimize import brentq
from scipy.stats import norm

# 2010 WD81, star-subtracted, Huber score in sectors 19, 59 and 73 (gls-flux-results.md).
WD81 = (9.766, 6.023, 5.375)
# The 95 percent point of the family maximum of J (blind-s19-ccd3-cross-sector-results.md) and its level.
FAMILY_THRESHOLD, FAMILY_LEVEL = 5.77, 0.05
# V4 shell thresholds of CCD 3, and the published 7.95 of Han et al. 2026.
ONE_SECTOR = (6.047, 6.502, 6.615, 7.167, 7.95)


TABLE = Path(__file__).with_name("score-factors.tsv")


def injected_scores(path: Path = TABLE) -> tuple[float, ...]:
    """Geometric mean scores of the injected bodies in star-subtracted images under V2k30, sectors 19, 59 and 73."""
    logs: dict[str, list[float]] = {"19": [], "59": [], "73": []}
    with path.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["images"] == "star model" and row["background"] == "V2k30":
                logs[row["field"][7:9]].append(math.log(float(row["score"])))
    if not all(logs.values()):
        raise ValueError("a sector has no star-subtracted V2k30 row")
    return tuple(math.exp(sum(v) / len(v)) for v in logs.values())


def independent_members(threshold: float, level: float) -> float:
    """Independent trials whose maximum passes the threshold with probability level."""
    return level / float(norm.sf(threshold))


def joint_threshold(one: float, members: float) -> float:
    """The threshold that keeps the false-alarm rate of threshold one over members times as many trials."""
    target = float(norm.logsf(one)) - math.log(members)
    return float(brentq(lambda t: float(norm.logsf(t)) - target, one - 1e-9, 40.0))


def signal_gain(scores: tuple[float, ...]) -> float:
    return math.sqrt(sum(z * z for z in scores)) / scores[0]


def net_depth(one: float, members: float, gain: float) -> float:
    """Magnitudes gained by the joint search; negative where the trials cost more than the signal."""
    return 2.5 * math.log10(gain * one / joint_threshold(one, members))


def largest_family(one: float, gain: float) -> float:
    return math.exp(float(norm.logsf(one)) - float(norm.logsf(gain * one)))


def main() -> None:
    members = independent_members(FAMILY_THRESHOLD, FAMILY_LEVEL)
    print(f"independent members {members:.2e}")
    for name, scores in (("2010 WD81", WD81), ("injected bodies", injected_scores())):
        gain = signal_gain(scores)
        print(f"{name}: signal gain {gain:.3f}")
        print("T1\tT3\tnet_mag\tlargest_family")
        for one in ONE_SECTOR:
            print(
                f"{one:.3f}\t{joint_threshold(one, members):.2f}\t{net_depth(one, members, gain):+.3f}"
                f"\t{largest_family(one, gain):.1e}"
            )


if __name__ == "__main__":
    main()
