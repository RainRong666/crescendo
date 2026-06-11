"""
Compatibility shim for `arq worker.WorkerSettings` when run from backend/.

Prefer (after `pip install -e .`): arq crescendo.bootstrap.worker.WorkerSettings
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from crescendo.bootstrap.worker import WorkerSettings  # noqa: E402

__all__ = ["WorkerSettings"]
