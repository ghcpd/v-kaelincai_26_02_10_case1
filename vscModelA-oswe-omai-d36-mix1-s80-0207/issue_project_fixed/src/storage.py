"""
Storage layer for chat messages and sessions.
Simulates database storage using in-memory data structures.
"""
import json
import re
from typing import List, Optional, Dict
from src.models import ChatMessage, ChatSession


class ChatStorage:
    """Handles storage and retrieval of chat data."""
    
    def __init__(self):
        self.sessions: Dict[str, ChatSession] = {}
        self.messages: Dict[str, List[ChatMessage]] = {}
    
    def mask_sensitive_data(self, content: str) -> str:
        """Mask sensitive information in a message string.

        Detects common patterns such as passwords, codes, tokens, and
        redacts the sensitive portion while leaving the surrounding text intact.
        """
        # Patterns with associated redaction strings
        patterns = [
            (r"(?i)(password\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(my password\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(pwd\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(verification code\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(sms code\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(code\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
            (r"(?i)(token\s*(?:is|:)?\s*)(\S+)", "****"),
            (r"(?i)(api token\s*(?:is|:)?\s*)(\S+)", "****"),
            (r"(?i)(secret key\s*(?:is|:)?\s*)(\S+)", "[REDACTED]"),
        ]
        masked = content
        for pat, replacement in patterns:
            masked = re.sub(pat, r"\1" + replacement, masked)
        return masked

    def save_message(self, message: ChatMessage) -> None: 
        """
        Save a chat message to storage.
        
        🚨 SECURITY ISSUE: Messages are stored as-is without any sanitization.
        Sensitive information like passwords, tokens, and credentials are stored in plaintext.
        """
        if message.session_id not in self.messages:
            self.messages[message.session_id] = []
        
        # Mask sensitive data before storing
        message.content = self.mask_sensitive_data(message.content)
        self.messages[message.session_id].append(message)
    
    def get_session_messages(self, session_id: str) -> List[ChatMessage]:
        """
        Retrieve all messages for a given session.
        
        🚨 SECURITY ISSUE: Returns messages with sensitive information exposed.
        Any agent or system with access can view plaintext passwords and tokens.
        """
        # BUG: Returns raw messages without masking sensitive content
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
        
        🚨 SECURITY ISSUE: Exports raw data including sensitive information.
        This could be logged, sent to analytics, or stored in backups.
        """
        messages = self.get_session_messages(session_id)
        session = self.get_session(session_id)
        
        if not session:
            return json.dumps({"error": "Session not found"})
        
        # BUG: Sensitive data is exported without redaction
        export_data = {
            "session": session.to_dict(),
            "messages": [msg.to_dict() for msg in messages]
        }
        
        return json.dumps(export_data, indent=2)
