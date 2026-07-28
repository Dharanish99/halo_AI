"""SessionManager handling isolated engineering sessions and artifact chains."""

import threading
from datetime import datetime, timezone
from typing import Dict, List, Optional
from loguru import logger

from app.mcp.models import SessionDescriptor
from app.mcp.exceptions import SessionError


class SessionManager:
    """Thread-safe manager isolating engineering sessions, artifact chains, and project states."""

    def __init__(self) -> None:
        """Initialize SessionManager."""
        self._sessions: Dict[str, SessionDescriptor] = {}
        self._lock = threading.Lock()
        logger.debug("Initialized SessionManager.")

    def create_session(self, project_id: str = "Unassigned") -> SessionDescriptor:
        """Create a new isolated engineering session."""
        with self._lock:
            session = SessionDescriptor(project_id=project_id)
            self._sessions[session.session_id] = session
            logger.info(f"Created engineering session: '{session.session_id}' for project: '{project_id}'")
            return session

    def get_session(self, session_id: str) -> SessionDescriptor:
        """Fetch session descriptor by session_id. Auto-creates default if empty."""
        with self._lock:
            if not session_id:
                if "default-session" not in self._sessions:
                    self._sessions["default-session"] = SessionDescriptor(session_id="default-session", project_id="Default Project")
                return self._sessions["default-session"]

            if session_id not in self._sessions:
                # Auto-register session ID to allow seamless multi-tool workflows
                self._sessions[session_id] = SessionDescriptor(session_id=session_id, project_id="Project")
            
            return self._sessions[session_id]

    def update_session_artifact(
        self,
        session_id: str,
        artifact_key: str,
        artifact_data: Dict,
        new_stage: str,
    ) -> SessionDescriptor:
        """Store an artifact in the session artifact chain and update active stage."""
        with self._lock:
            session = self.get_session(session_id)
            session.artifacts[artifact_key] = artifact_data
            session.active_stage = new_stage
            session.updated_at = datetime.now(timezone.utc).isoformat()
            if artifact_key == "context" and isinstance(artifact_data, dict):
                title = artifact_data.get("title")
                if title:
                    session.project_id = title
            logger.debug(f"Updated session '{session.session_id}' -> Stage: '{new_stage}', Artifact: '{artifact_key}'")
            return session

    def list_sessions(self) -> List[SessionDescriptor]:
        """List all active engineering sessions."""
        with self._lock:
            return list(self._sessions.values())

    def close_session(self, session_id: str) -> bool:
        """Close and remove an engineering session."""
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                logger.info(f"Closed engineering session: '{session_id}'")
                return True
            return False
