from __future__ import annotations

import os
from pathlib import Path
import sys

from gaon_hand.utils.paths import matplotlib_cache_dir


def configure_runtime() -> None:
    if getattr(sys, "frozen", False):
        cache_dir = Path.home() / ".gaonHand" / "cache" / "matplotlib"
    else:
        cache_dir = matplotlib_cache_dir()
    cache_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(cache_dir))
