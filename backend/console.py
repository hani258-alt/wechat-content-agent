"""Console output compatibility helpers."""

from __future__ import annotations

import sys


def configure_console() -> None:
    """Prefer UTF-8 console output and degrade safely on legacy terminals."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is None or not hasattr(stream, "reconfigure"):
            continue

        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
