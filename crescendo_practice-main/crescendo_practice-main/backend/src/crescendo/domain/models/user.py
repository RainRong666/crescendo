"""User domain model - pure dataclass, no framework deps."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    """A registered user. password_hash never leaves the persistence layer."""

    id: str
    email: str
    username: str
    password_hash: str
    created_at: datetime
