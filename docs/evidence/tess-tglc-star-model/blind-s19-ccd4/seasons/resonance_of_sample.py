"""The run of blind_s19_ccd4_resonance.py on another file of orbits.

resonance_of_sample.py ORBITS.tsv.gz OUT.tsv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import blind_s19_ccd4_resonance as resonance  # noqa: E402

if __name__ == "__main__":
    resonance.ORBITS = Path(sys.argv[1])
    sys.exit(resonance.main([sys.argv[2], "--orbits", "200", "--megayears", "10"]))
