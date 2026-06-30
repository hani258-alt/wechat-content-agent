"""Process bootstrap helpers for local development."""

from __future__ import annotations

import site
import sys
from pathlib import Path


def add_local_site_packages() -> None:
    """Add the project-local dependency directory to sys.path."""
    project_root = Path(__file__).resolve().parent.parent
    local_site_packages = project_root / ".venv" / "Lib" / "site-packages"

    if not local_site_packages.exists():
        return

    local_site_packages_str = str(local_site_packages)
    if local_site_packages_str not in sys.path:
        site.addsitedir(local_site_packages_str)
