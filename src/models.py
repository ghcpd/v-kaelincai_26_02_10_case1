"""
Data models for the chat system.
"""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional


@dataclass
class ChatMessage:
    """Represents a single chat message."""
    message_id: str
    session_id: str
    sender: str  # 'user' or 'agent'
    content: str
    timestamp: str
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ChatSession:
    """Represents a customer service chat session."""
    session_id: str
    user_id: str
    agent_id: Optional[str]
    status: str  # 'active', 'closed'
    created_at: str
    messages: list
    
    def to_dict(self):
        return {
            'session_id': self.session_id,
            'user_id': self.user_id,
            'agent_id': self.agent_id,
            'status': self.status,
            'created_at': self.created_at,
            'messages': [msg.to_dict() if isinstance(msg, ChatMessage) else msg for msg in self.messages]
        }
