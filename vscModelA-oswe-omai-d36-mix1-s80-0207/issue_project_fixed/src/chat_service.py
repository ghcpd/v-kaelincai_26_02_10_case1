"""
Customer service chat service - main business logic.
Handles chat sessions and message processing.
"""
from datetime import datetime
from typing import List
from src.models import ChatMessage, ChatSession
from src.storage import ChatStorage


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
        
        🚨 SECURITY ISSUE: No validation or sanitization of message content.
        Users may type passwords, verification codes, or other sensitive data
        that will be stored and visible to all agents.
        
        Args:
            session_id: The chat session ID
            sender: 'user' or 'agent'
            content: The message content (MAY CONTAIN SENSITIVE DATA!)
        
        Returns:
            The created ChatMessage object
        """
        message_id = f"msg_{datetime.now().timestamp()}"
        
        # BUG: Message content is not checked for sensitive patterns
        # Common sensitive patterns that should be masked:
        # - "password is", "my password:", "pwd:", etc.
        # - "verification code", "code is", "SMS code", etc.
        # - "token:", "api key:", "secret:", etc.
        # - Credit card numbers, SSN, etc.
        
        # Mask sensitive data before creating message object
        masked_content = self.storage.mask_sensitive_data(content) if hasattr(self.storage, 'mask_sensitive_data') else content
        message = ChatMessage(
            message_id=message_id,
            session_id=session_id,
            sender=sender,
            content=masked_content,  # store masked content
            timestamp=datetime.now().isoformat()
        )
        
        self.storage.save_message(message)
        return message
    
    def get_chat_history(self, session_id: str) -> List[ChatMessage]:
        """
        Retrieve chat history for a session.
        
        🚨 SECURITY ISSUE: Returns unmasked messages.
        Agents viewing chat history can see passwords and tokens in plaintext.
        """
        # BUG: No masking applied when retrieving history
        return self.storage.get_session_messages(session_id)
    
    def export_chat_transcript(self, session_id: str) -> str:
        """
        Export chat transcript for reporting/audit purposes.
        
        🚨 SECURITY ISSUE: Exported transcripts contain sensitive data.
        These files may be stored insecurely or shared inappropriately.
        """
        # BUG: Exports contain raw sensitive data
        return self.storage.export_session_to_json(session_id)
    
    def close_session(self, session_id: str) -> None:
        """Close a chat session."""
        session = self.storage.get_session(session_id)
        if session:
            session.status = 'closed'
            self.storage.save_session(session)
