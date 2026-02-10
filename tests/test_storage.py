"""
Test suite for ChatStorage - exposes sensitive data leakage issues.

These tests SHOULD FAIL with the current implementation, demonstrating
the security vulnerability where sensitive information is stored and
retrieved without any masking or sanitization.
"""
import pytest
from src.storage import ChatStorage
from src.models import ChatMessage, ChatSession


class TestSensitiveDataLeakage:
    """Tests that verify sensitive data SHOULD be masked (currently failing)."""
    
    def setup_method(self):
        """Setup test storage before each test."""
        self.storage = ChatStorage()
        self.session_id = "test_session_001"
    
    def test_password_should_be_masked_in_storage(self):
        """
        TEST CASE 1: Password Exposure in Storage
        
        SCENARIO:
        User types their password in the chat (common when agent asks for verification).
        
        EXPECTED: Password should be masked (e.g., "my password is ********")
        ACTUAL: Password is stored in plaintext
        
        This test FAILS, exposing the security issue.
        """
        # User sends message containing password
        message = ChatMessage(
            message_id="msg_001",
            session_id=self.session_id,
            sender="user",
            content="I can't login. My password is abc123456",
            timestamp="2026-02-10T10:00:00"
        )
        
        # Save message
        self.storage.save_message(message)
        
        # Retrieve stored messages
        stored_messages = self.storage.get_session_messages(self.session_id)
        stored_content = stored_messages[0].content
        
        # ASSERTION: Password should be masked
        assert "abc123456" not in stored_content, \
            "SECURITY ISSUE: Password is stored in plaintext!"
        
        assert "********" in stored_content or "[REDACTED]" in stored_content, \
            "Expected password to be masked with asterisks or [REDACTED]"
    
    def test_verification_code_should_be_masked(self):
        """
        TEST CASE 2: Verification Code Exposure
        
        SCENARIO:
        User shares SMS verification code in chat.
        
        EXPECTED: Code should be redacted
        ACTUAL: Code is stored in plaintext
        """
        message = ChatMessage(
            message_id="msg_002",
            session_id=self.session_id,
            sender="user",
            content="The verification code is 123456",
            timestamp="2026-02-10T10:01:00"
        )
        
        self.storage.save_message(message)
        
        stored_messages = self.storage.get_session_messages(self.session_id)
        stored_content = stored_messages[0].content
        
        # ASSERTION: Verification code should be masked
        assert "123456" not in stored_content, \
            "SECURITY ISSUE: Verification code is stored in plaintext!"
    
    def test_api_token_should_be_redacted_in_export(self):
        """
        TEST CASE 3: API Token in Exported Transcript
        
        SCENARIO:
        User accidentally shares API token in chat.
        Export function is used for reports/audits.
        
        EXPECTED: Token should be redacted in export
        ACTUAL: Token is included in export
        """
        # Create session
        session = ChatSession(
            session_id=self.session_id,
            user_id="user_123",
            agent_id="agent_456",
            status="active",
            created_at="2026-02-10T10:00:00",
            messages=[]
        )
        self.storage.save_session(session)
        
        # User shares API token
        message = ChatMessage(
            message_id="msg_003",
            session_id=self.session_id,
            sender="user",
            content="My API token is sk_live_abcdef123456789",
            timestamp="2026-02-10T10:02:00"
        )
        self.storage.save_message(message)
        
        # Export session
        export_json = self.storage.export_session_to_json(self.session_id)
        
        # ASSERTION: Token should be redacted in export
        assert "sk_live_abcdef123456789" not in export_json, \
            "SECURITY ISSUE: API token is exposed in exported transcript!"
        
        assert "[REDACTED]" in export_json or "****" in export_json, \
            "Expected sensitive data to be redacted in export"


class TestMultipleSensitivePatterns:
    """Test detection of various sensitive data patterns."""
    
    def setup_method(self):
        self.storage = ChatStorage()
        self.session_id = "test_session_002"
    
    def test_multiple_sensitive_keywords_should_be_detected(self):
        """
        TEST CASE 4: Multiple Sensitive Patterns
        
        Tests various common patterns where users share sensitive information.
        """
        sensitive_messages = [
            "my password: P@ssw0rd123",
            "pwd is qwerty",
            "the code is 999888",
            "sms code: 123456",
            "token: bearer_xyz789",
            "secret key abc123"
        ]
        
        for idx, msg_content in enumerate(sensitive_messages):
            message = ChatMessage(
                message_id=f"msg_{idx}",
                session_id=self.session_id,
                sender="user",
                content=msg_content,
                timestamp=f"2026-02-10T10:0{idx}:00"
            )
            self.storage.save_message(message)
        
        # Retrieve all messages
        stored_messages = self.storage.get_session_messages(self.session_id)
        
        # Check each message for exposed sensitive data
        for msg in stored_messages:
            # These patterns should NOT be present in stored content
            sensitive_patterns = [
                "P@ssw0rd123", "qwerty", "999888", 
                "123456", "bearer_xyz789", "abc123"
            ]
            
            for pattern in sensitive_patterns:
                if pattern in msg.content:
                    pytest.fail(
                        f"SECURITY ISSUE: Sensitive pattern '{pattern}' "
                        f"found in stored message: {msg.content}"
                    )
