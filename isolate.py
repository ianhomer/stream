#!/usr/bin/env python3
import sys
from pathlib import Path

sys.dont_write_bytecode = True
# resolve() follows a link to this script, back into the clone
REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "packages"))

from stream import isolate_claude_code  # noqa: E402
from stream.isolate import main  # noqa: E402

sys.exit(main(sys.argv[1:], REPO, isolate_claude_code))
