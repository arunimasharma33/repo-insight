from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

from app.models.schemas import RepoMeta
from app.services.repo_analyzer import RepoIndex
from app.services.vector_store import RepoVectorStore


@dataclass
class Session:
    session_id: str
    meta: RepoMeta
    index: RepoIndex
    vector_store: RepoVectorStore
    repo_path: Path


class SessionStore:
    """
    Simple thread-safe in-memory session registry.

    This is intentionally process-local: it's enough for a single backend
    instance (as shipped in docker-compose). For a horizontally-scaled
    deployment, swap this for Redis without touching agents/routers — they
    only depend on the get/put/delete interface below.
    """

    def __init__(self) -> None:
        self._sessions: Dict[str, Session] = {}
        self._lock = threading.Lock()

    def create_id(self) -> str:
        return uuid.uuid4().hex

    def put(self, session: Session) -> None:
        with self._lock:
            self._sessions[session.session_id] = session

    def get(self, session_id: str) -> Optional[Session]:
        with self._lock:
            return self._sessions.get(session_id)

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)


session_store = SessionStore()
