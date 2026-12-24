#!/usr/bin/env python3
import sys
from pathlib import Path

sys.dont_write_bytecode = True
# resolve() follows a link to this script, back into the clone
SCRIPT = Path(__file__).resolve()
sys.path.insert(0, str(SCRIPT.parent / "packages"))

from stream.agent import main  # noqa: E402

sys.exit(main(sys.argv[1:], SCRIPT))
