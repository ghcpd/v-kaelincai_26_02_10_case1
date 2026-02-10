"""
Storage layer for chat messages and sessions.
Simulates database storage using in-memory data structures.
"""
import json
from typing import List, Optional, Dict
import re
from src.models import ChatMessage, ChatSession


def mask_sensitive_data(content: str) -> str:
    """
    Mask sensitive information in chat messages.
    
    Detects common patterns of sensitive data and replaces them with asterisks.
    """
    patterns = [
        (r'password\s+is\s+(\S+)', 'password is ********'),
        (r'password\s*:\s*(\S+)', 'password ********'),
        (r'pwd\s+is\s+(\S+)', 'pwd is ********'),
        (r'pwd\s*:\s*(\S+)', 'pwd ********'),
        (r'code\s+is\s+(\d+)', 'code is ********'),
        (r'code\s*:\s*(\d+)', 'code ********'),
        (r'verification code\s+is\s+(\d+)', 'verification code is ********'),
        (r'verification code\s*:\s*(\d+)', 'verification code ********'),
        (r'sms code\s+is\s+(\d+)', 'sms code is ********'),
        (r'sms code\s*:\s*(\d+)', 'sms code ********'),
        (r'token\s+is\s+(\S+)', 'token is ********'),
        (r'token\s*:\s*(\S+)', 'token ********'),
        (r'api key\s+is\s+(\S+)', 'api key is ********'),
        (r'api key\s*:\s*(\S+)', 'api key ********'),
        (r'secret\s+is\s+(\S+)', 'secret is ********'),
        (r'secret\s*:\s*(\S+)', 'secret ********'),
        (r'access token\s+is\s+(\S+)', 'access token is ********'),
        (r'access token\s*:\s*(\S+)', 'access token ********'),
        (r'secret key\s+(\S+)', 'secret key ********'),
    ]
    
    for pattern, replacement in patterns:
        content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
    
    return content


class ChatStorage:
    """Handles storage and retrieval of chat data."""
    
    def __init__(self):
        self.sessions: Dict[str, ChatSession] = {}
        self.messages: Dict[str, List[ChatMessage]] = {}
    
    def save_message(self, message: ChatMessage) -> None:
        """
        Save a chat message to storage.
        
        🚨 SECURITY ISSUE: Messages are stored as-is without any sanitization.
        Sensitive information like passwords, tokens, and credentials are stored in plaintext.
        """
        if message.session_id not in self.messages:
            self.messages[message.session_id] = []
        
        # Mask sensitive data before storing
        masked_message = ChatMessage(
            message_id=message.message_id,
            session_id=message.session_id,
            sender=message.sender,
            content=mask_sensitive_data(message.content),
            timestamp=message.timestamp
        )
        
        self.messages[message.session_id].append(masked_message)
    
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
