"""
Sensitive data masking module.

Detects and masks sensitive information like passwords, tokens, and verification codes
before storage and retrieval.
"""
import re
from typing import Optional


class SensitiveDataMasker:
    """Detects and masks sensitive data in chat messages."""
    
    # Patterns for detecting sensitive information
    # Format: (pattern, replacement_placeholder)
    SENSITIVE_PATTERNS = [
        # Password patterns - most specific first
        (r'(?i)(my\s+password)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(password)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(password\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(pwd)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(pwd\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(passwd)\s*:\s*([^\s]+)', r'\1: ********'),
        
        # Verification code patterns
        (r'(?i)(verification\s+code\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(verification\s+code)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(sms\s+code\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(sms\s+code)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(the\s+code\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(code)\s*:\s*(\d+)', r'\1: ********'),
        
        # Token and key patterns - most specific first
        (r'(?i)(here\s+is\s+my\s+access\s+token)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(access\s+token)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(token)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(token\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(api\s+key)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(api\s+key\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(api\s+token)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(secret\s+key)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(secret\s+key\s+is)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(secret\s+key)\s+([^\s]+)', r'\1 ********'),  # "secret key abc123"
        (r'(?i)(secret)\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(bearer)\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(here\s+is\s+my\s+(?:token|key|credential|secret))\s+([^\s]+)', r'\1 ********'),
        (r'(?i)(my\s+(?:token|key|credential|secret))\s*:\s*([^\s]+)', r'\1: ********'),
        (r'(?i)(my\s+(?:token|key|credential|secret)\s+is)\s+([^\s]+)', r'\1 ********'),
        
        # API key with specific prefixes (match these before generic patterns)
        (r'(sk_live_[a-zA-Z0-9_]+)', '[REDACTED_API_KEY]'),
        (r'(sk_test_[a-zA-Z0-9_]+)', '[REDACTED_API_KEY]'),
        
        # JWT tokens - match base64url encoded tokens (with or without dots)
        (r'(eyJ[a-zA-Z0-9_\-]+(?:\.[a-zA-Z0-9_\-]+){0,2})', '[TOKEN_REDACTED]'),
        
        # Generic alphanumeric tokens (common patterns like bearer_xyz789)
        (r'\b(bearer_[a-zA-Z0-9_]+)\b', '[TOKEN_REDACTED]'),
        
        # Phone numbers (various formats)
        (r'(\+?1?\s?)?(\(?\d{3}\)?[\s.-]?)(\d{3}[\s.-]?)(\d{4})', r'[PHONE_REDACTED]'),
    ]
    
    @staticmethod
    def mask_sensitive_data(content: str) -> str:
        """
        Mask sensitive information in the given content.
        
        Args:
            content: The message content to mask
            
        Returns:
            The content with sensitive data masked
        """
        masked_content = content
        
        # Apply each pattern
        for pattern, replacement in SensitiveDataMasker.SENSITIVE_PATTERNS:
            masked_content = re.sub(pattern, replacement, masked_content)
        
        return masked_content
    
    @staticmethod
    def contains_sensitive_data(content: str) -> bool:
        """
        Check if content contains sensitive data patterns.
        
        Args:
            content: The message content to check
            
        Returns:
            True if sensitive data is detected, False otherwise
        """
        for pattern, _ in SensitiveDataMasker.SENSITIVE_PATTERNS:
            if re.search(pattern, content):
                return True
        return False
