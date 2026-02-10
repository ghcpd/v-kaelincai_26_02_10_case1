"""
Storage layer for chat messages and sessions.
Simulates database storage using in-memory data structures.
"""
import json
from typing import List, Optional, Dict
from src.models import ChatMessage, ChatSession
from src.sensitive_data_masker import SensitiveDataMasker


class ChatStorage:
    """Handles storage and retrieval of chat data."""
    
    def __init__(self):
        self.sessions: Dict[str, ChatSession] = {}
        self.messages: Dict[str, List[ChatMessage]] = {}
    
    def save_message(self, message: ChatMessage) -> None:
        """
        Save a chat message to storage.
        
        ✅ SECURITY FIX: Messages are masked for sensitive information before storage.
        Sensitive information like passwords, tokens, and credentials are masked.
        """
        if message.session_id not in self.messages:
            self.messages[message.session_id] = []
        
        # SECURITY FIX: Mask sensitive data before storing
        masked_content = SensitiveDataMasker.mask_sensitive_data(message.content)
        
        # Create a new message object with masked content
        masked_message = ChatMessage(
            message_id=message.message_id,
            session_id=message.session_id,
            sender=message.sender,
            content=masked_content,
            timestamp=message.timestamp
        )
        
        self.messages[message.session_id].append(masked_message)
    
    def get_session_messages(self, session_id: str) -> List[ChatMessage]:
        """
        Retrieve all messages for a given session.
        
        ✅ SECURITY FIX: Returns messages with sensitive information already masked.
        Any agent or system with access sees only masked sensitive data.
        """
        # Messages are already masked at storage time
        return self.messages.get(session_id, [])
    
    def save_session(self, session: ChatSession) -> None:
        """Save a chat session."""
        self.sessions[session.session_id] = session
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Retrieve a chat session."""
        return self.sessions.get(session_id)
    
    def export_session_to_json(self, session_id: str) -> str:
        """
        Export session data to JSON format.
        
        ✅ SECURITY FIX: Data is already masked before export.
        Exported transcripts do not contain sensitive information.
        """
        messages = self.get_session_messages(session_id)
        session = self.get_session(session_id)
        
        if not session:
            return json.dumps({"error": "Session not found"})
        
        # Data is already masked at message storage time
        export_data = {
            "session": session.to_dict(),
            "messages": [msg.to_dict() for msg in messages]
        }
        
        return json.dumps(export_data, indent=2)
