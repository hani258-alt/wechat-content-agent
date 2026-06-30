"""Project-local Python startup customizations."""

from __future__ import annotations

import site
from pathlib import Path


LOCAL_SITE_PACKAGES = Path(__file__).resolve().parent / ".venv" / "Lib" / "site-packages"

if LOCAL_SITE_PACKAGES.exists():
    site.addsitedir(str(LOCAL_SITE_PACKAGES))
