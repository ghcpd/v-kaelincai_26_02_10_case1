"""
Customer service chat service - main business logic.
Handles chat sessions and message processing.
"""
from datetime import datetime
from typing import List
from src.models import ChatMessage, ChatSession
from src.storage import ChatStorage
from src.sensitive_data_masker import SensitiveDataMasker


class CustomerServiceChatService:
    """
    Main service for handling customer service chat interactions.
    
    🚨 SECURITY VULNERABILITY: This service does not implement any
    sensitive data detection or masking mechanisms.
    """
    
    def __init__(self, storage: ChatStorage = None):
        self.storage = storage or ChatStorage()
    
    def create_session(self, user_id: str, agent_id: str = None) -> ChatSession:
        """Create a new chat session."""
        session_id = f"session_{datetime.now().timestamp()}"
        session = ChatSession(
            session_id=session_id,
            user_id=user_id,
            agent_id=agent_id,
            status='active',
            created_at=datetime.now().isoformat(),
            messages=[]
        )
        self.storage.save_session(session)
        return session
    
    def send_message(self, session_id: str, sender: str, content: str) -> ChatMessage:
        """
        Send a message in a chat session.
        
        ✅ SECURITY FIX: Message content is validated and masked for sensitive information
        before storage. Passwords, verification codes, tokens, and other sensitive data
        are automatically masked.
        
        Args:
            session_id: The chat session ID
            sender: 'user' or 'agent'
            content: The message content (automatically masked if contains sensitive data)
        
        Returns:
            The created ChatMessage object with masked content
        """
        message_id = f"msg_{datetime.now().timestamp()}"
        
        # SECURITY FIX: Mask sensitive data in the content
        masked_content = SensitiveDataMasker.mask_sensitive_data(content)
        
        message = ChatMessage(
            message_id=message_id,
            session_id=session_id,
            sender=sender,
            content=masked_content,
            timestamp=datetime.now().isoformat()
        )
        
        self.storage.save_message(message)
        return message
    
    def get_chat_history(self, session_id: str) -> List[ChatMessage]:
        """
        Retrieve chat history for a session.
        
        ✅ SECURITY FIX: Returns masked messages.
        Agents viewing chat history will not see passwords and tokens in plaintext.
        """
        # Messages are already masked at storage time
        return self.storage.get_session_messages(session_id)
    
    def export_chat_transcript(self, session_id: str) -> str:
        """
        Export chat transcript for reporting/audit purposes.
        
        ✅ SECURITY FIX: Exported transcripts have sensitive data masked.
        Files can be safely stored or shared without exposing credentials.
        """
        # Data is masked at storage time
        return self.storage.export_session_to_json(session_id)
    
    def close_session(self, session_id: str) -> None:
        """Close a chat session."""
        session = self.storage.get_session(session_id)
        if session:
            session.status = 'closed'
            self.storage.save_session(session)
