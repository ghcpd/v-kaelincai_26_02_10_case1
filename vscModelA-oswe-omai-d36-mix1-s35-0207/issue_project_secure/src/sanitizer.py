"""
Utility functions for sanitizing sensitive data in chat messages.
"""
import re


def sanitize_content(content: str) -> str:
    """Mask sensitive information in a message string.

    This function looks for common patterns like passwords, verification
    codes, tokens, API keys, secret keys, etc., and replaces the sensitive
    values with a fixed mask ("********"). The matching is case-insensitive
    and handles a variety of keyword formats.

    Args:
        content: The original message content.

    Returns:
        The sanitized message content with sensitive values masked.
    """
    patterns = [
        re.compile(r"(?i)(password(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(pwd(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(verification code(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(sms code(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(code(?:\s*is|\s*:)?\s*)(\d+?)"),
        re.compile(r"(?i)(token(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(api token(?:\s*is|\s*:)?\s*)(\S+)"),
        re.compile(r"(?i)(secret key(?:\s*is|\s*:)?\s*)(\S+)")
    ]

    for pat in patterns:
        content = pat.sub(lambda m: m.group(1) + "********", content)
    return content
