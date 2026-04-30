import uuid
from datetime import datetime


class SessionManager:
    """Manages temporary sessions for story mapping and quizzes."""

    def __init__(self):
        self.sessions = {}

    def create_session(self, mapping_result: dict) -> str:
        """Create a new session and return session ID."""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            'mapping': mapping_result,
            'created_at': datetime.utcnow(),
            'quiz_state': {
                'current_index': 0,
                'score': 0,
                'total': 0
            }
        }
        return session_id

    def get_session(self, session_id: str) -> dict:
        """Get session data."""
        return self.sessions.get(session_id)

    def update_quiz_state(self, session_id: str, state: dict):
        """Update quiz state for a session."""
        if session_id in self.sessions:
            self.sessions[session_id]['quiz_state'].update(state)

    def clear_old_sessions(self, max_age_hours: int = 24):
        """Clear sessions older than max_age_hours."""
        now = datetime.utcnow()
        to_remove = []

        for sid, data in self.sessions.items():
            age = (now - data['created_at']).total_seconds() / 3600
            if age > max_age_hours:
                to_remove.append(sid)

        for sid in to_remove:
            del self.sessions[sid]


# Global session manager instance
session_manager = SessionManager()
