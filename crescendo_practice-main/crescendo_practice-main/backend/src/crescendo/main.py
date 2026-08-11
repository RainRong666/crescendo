"""Compatibility entrypoint — implementation lives in bootstrap/api.py."""
from crescendo.bootstrap.api import app, create_app

__all__ = ["app", "create_app"]
