"""
Test suite for CustomerServiceChatService - exposes credential leakage in business logic.

These tests SHOULD FAIL, demonstrating that the chat service does not
implement proper security measures for handling sensitive customer data.
"""
import pytest
import json
from src.chat_service import CustomerServiceChatService
from src.storage import ChatStorage


class TestChatServiceSecurityIssues:
    """Tests that expose security vulnerabilities in the chat service."""
    
    def setup_method(self):
        """Setup before each test."""
        self.storage = ChatStorage()
        self.service = CustomerServiceChatService(self.storage)
    
    def test_user_password_should_not_be_visible_in_chat_history(self):
        """
        TEST CASE 5: Password Visible in Chat History
        
        REAL-WORLD SCENARIO:
        1. User contacts support: "I can't login to my account"
        2. Untrained agent asks: "What's your password?"
        3. User types their password in chat
        4. Another agent reviews the chat history later
        
        EXPECTED: Password should be masked in history view
        ACTUAL: Password is visible to all agents with access
        
        BUSINESS IMPACT:
        - Internal staff can see user passwords
        - Potential for account takeover by malicious employees
        - Violates data protection regulations
        """
        # Create session
        session = self.service.create_session(user_id="user_wang", agent_id="agent_001")
        session_id = session.session_id
        
        # Simulate conversation
        self.service.send_message(session_id, "user", "I can't login to my account")
        self.service.send_message(session_id, "agent", "Can you provide your password for verification?")
        self.service.send_message(session_id, "user", "Sure, my password is Myp@ssw0rd2024")
        
        # Agent retrieves chat history
        history = self.service.get_chat_history(session_id)
        
        # Find the message with password
        password_message = [msg for msg in history if "password is" in msg.content.lower()]
        
        assert len(password_message) > 0, "Test setup issue: password message not found"
        
        # ASSERTION: Password should be masked
        password_msg_content = password_message[0].content
        assert "Myp@ssw0rd2024" not in password_msg_content, \
            "SECURITY VULNERABILITY: User password is visible in plaintext in chat history!"
        
        assert "********" in password_msg_content or "[REDACTED]" in password_msg_content, \
            "Expected password to be masked in chat history"
    
    def test_exported_transcript_should_not_contain_credentials(self):
        """
        TEST CASE 6: Credentials in Exported Transcripts
        
        REAL-WORLD SCENARIO:
        - Chat transcripts are exported for quality assurance
        - Exports are stored in shared drives or sent via email
        - Files may be accessed by QA team, managers, or external auditors
        
        EXPECTED: Sensitive data redacted in exports
        ACTUAL: Full credentials visible in exported files
        
        BUSINESS IMPACT:
        - Credentials leaked through QA processes
        - Risk of data breach if export files are compromised
        - Compliance violations (GDPR, PCI-DSS, etc.)
        """
        # Create session
        session = self.service.create_session(user_id="user_li", agent_id="agent_002")
        session_id = session.session_id
        
        # User shares multiple sensitive pieces of information
        self.service.send_message(session_id, "user", "I need help with payment issues")
        self.service.send_message(session_id, "agent", "Please verify your identity")
        self.service.send_message(
            session_id, 
            "user", 
            "My phone is 13800138000, last order #OR123456. The SMS code is 456789"
        )
        self.service.send_message(
            session_id,
            "user",
            "Also my account password is SecureP@ss999"
        )
        
        # Export transcript (e.g., for QA review)
        transcript = self.service.export_chat_transcript(session_id)
        transcript_dict = json.loads(transcript)
        
        # ASSERTION: Sensitive data should be redacted in export
        transcript_str = json.dumps(transcript_dict)
        
        assert "456789" not in transcript_str, \
            "SECURITY ISSUE: SMS verification code exposed in export!"
        
        assert "SecureP@ss999" not in transcript_str, \
            "SECURITY ISSUE: Password exposed in export!"
        
        # Should contain redaction markers
        assert "[REDACTED]" in transcript_str or "****" in transcript_str, \
            "Export should contain redaction markers for sensitive data"
    
    def test_credentials_should_be_masked_in_real_time(self):
        """
        TEST CASE 7: Real-time Message Masking
        
        SCENARIO:
        When a message containing credentials is sent,
        it should be immediately masked before storage.
        
        EXPECTED: send_message() returns masked content
        ACTUAL: Returns original content with credentials
        """
        session = self.service.create_session(user_id="user_003", agent_id="agent_003")
        session_id = session.session_id
        
        # User sends message with token
        message = self.service.send_message(
            session_id,
            "user",
            "Here is my access token: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
        )
        
        # ASSERTION: Returned message should have masked token
        assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in message.content, \
            "SECURITY ISSUE: Token returned without masking!"
        
        assert "[TOKEN_REDACTED]" in message.content or "****" in message.content, \
            "Expected token to be masked in returned message"


class TestEdgeCases:
    """Test edge cases and complex scenarios."""
    
    def setup_method(self):
        self.service = CustomerServiceChatService()
    
    def test_case_insensitive_detection(self):
        """Sensitive keywords should be detected case-insensitively."""
        session = self.service.create_session(user_id="user_004")
        session_id = session.session_id
        
        # Various capitalizations
        messages = [
            "My PASSWORD is Test123",
            "the VERIFICATION CODE is 111222",
            "Token: abc_XYZ_789"
        ]
        
        for msg_text in messages:
            self.service.send_message(session_id, "user", msg_text)
        
        history = self.service.get_chat_history(session_id)
        
        for msg in history:
            # Check that actual sensitive values are masked
            assert "Test123" not in msg.content, "Password 'Test123' should be masked"
            assert "111222" not in msg.content, "Code '111222' should be masked"
            assert "abc_XYZ_789" not in msg.content, "Token 'abc_XYZ_789' should be masked"
