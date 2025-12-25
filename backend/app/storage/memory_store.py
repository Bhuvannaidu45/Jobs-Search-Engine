"""
In-memory storage for parsed resumes.
Structure is designed to be Supabase-ready for future migration.
"""

import uuid
from typing import Dict, Optional
from datetime import datetime
from ..models import ParsedResume


class MemoryStore:
    """In-memory storage with Supabase-compatible structure."""
    
    def __init__(self):
        """Initialize the memory store."""
        # Structure: {session_id: {"resume": ParsedResume, "created_at": datetime}}
        self._store: Dict[str, dict] = {}
    
    def generate_session_id(self) -> str:
        """Generate a unique session ID."""
        return str(uuid.uuid4())
    
    def store_resume(self, session_id: str, parsed_resume: ParsedResume) -> None:
        """
        Store a parsed resume with session ID.
        
        Args:
            session_id: Unique session identifier
            parsed_resume: Parsed resume data
        """
        self._store[session_id] = {
            "resume": parsed_resume,
            "created_at": datetime.utcnow()
        }
    
    def get_resume(self, session_id: str) -> Optional[ParsedResume]:
        """
        Retrieve a parsed resume by session ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            ParsedResume if found, None otherwise
        """
        session_data = self._store.get(session_id)
        if session_data:
            return session_data["resume"]
        return None
    
    def delete_resume(self, session_id: str) -> bool:
        """
        Delete a resume from storage.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted, False if not found
        """
        if session_id in self._store:
            del self._store[session_id]
            return True
        return False
    
    def clear_all(self) -> None:
        """Clear all stored resumes (for testing/cleanup)."""
        self._store.clear()
    
    def get_session_count(self) -> int:
        """Get the total number of active sessions."""
        return len(self._store)


# Global instance
memory_store = MemoryStore()
