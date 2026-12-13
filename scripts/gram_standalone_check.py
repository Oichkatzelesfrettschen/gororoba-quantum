"""Check the standalone Kingston plan at each wrapper boundary."""

import os
import sys
from pathlib import Path

from gram_transfer_check import verify_standalone

if __name__ == "__main__":
    print(verify_standalone(Path(os.environ["RUN"]), Path(sys.argv[1])))
