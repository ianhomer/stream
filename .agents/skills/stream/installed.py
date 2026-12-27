#!/usr/bin/env python3
import sys
from pathlib import Path

sys.dont_write_bytecode = True
# resolve() follows the links that install.py makes, back into the clone
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "packages"))

from stream.installed import main  # noqa: E402

sys.exit(main(sys.argv[1:], REPO))
