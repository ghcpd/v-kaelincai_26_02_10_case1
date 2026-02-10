# Customer Service Chat System - Security Demo Project

## 🎯 Project Overview

This is a minimal, runnable demonstration project that illustrates a **critical security vulnerability**: **Secrets Exposure / Credentials Leakage** in a customer service chat system.

### Business Context

An e-commerce platform provides online customer service where users can chat with agents about account issues, orders, and refunds. 

**The Problem**: When agents ask users for passwords or verification codes for identity verification, this sensitive information is:
- ✅ Transmitted through the chat
- ✅ Stored in plaintext in the database
- ✅ Visible to all customer service staff
- ✅ Exported in transcripts without redaction
- ❌ Never masked, sanitized, or protected

## 🚨 Security Issue Category

**Category**: Security → Secrets Exposure  
**Type**: Token or Credential Leakage  
**Severity**: HIGH  
**Description**: Leaked credentials, tokens, or other sensitive information stored and exposed without proper protection.

## 📁 Project Structure

```
issue_project/
├── src/
│   ├── __init__.py
│   ├── models.py              # Data models (ChatMessage, ChatSession)
│   ├── storage.py             # Storage layer (⚠️ contains vulnerability)
│   └── chat_service.py        # Business logic (⚠️ contains vulnerability)
├── tests/
│   ├── __init__.py
│   ├── test_storage.py        # Tests exposing storage issues (4 tests)
│   └── test_chat_service.py   # Tests exposing service issues (5 tests)
├── data/
│   └── sample_chat.json       # Example chat with credential leakage
├── requirements.txt           # Python dependencies
├── run_tests.py              # Test runner script
├── KNOWN_ISSUE.md            # Detailed issue analysis
└── README.md                 # This file
```

## 🔧 Technology Stack

- **Language**: Python 3.8+
- **Testing**: pytest
- **Platform**: Windows 11 (cross-platform compatible)
- **Dependencies**: Minimal (pytest only)

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Run Tests (Shows the Vulnerability)

```powershell
python run_tests.py
```

Or directly with pytest:

```powershell
pytest -v tests/
```

### Expected Result

**All tests SHOULD FAIL** ❌ - This demonstrates the security vulnerability.

```
FAILED tests/test_storage.py::TestSensitiveDataLeakage::test_password_should_be_masked_in_storage
FAILED tests/test_storage.py::TestSensitiveDataLeakage::test_verification_code_should_be_masked
FAILED tests/test_storage.py::TestSensitiveDataLeakage::test_api_token_should_be_redacted_in_export
FAILED tests/test_storage.py::TestMultipleSensitivePatterns::test_multiple_sensitive_keywords_should_be_detected
FAILED tests/test_chat_service.py::TestChatServiceSecurityIssues::test_user_password_should_not_be_visible_in_chat_history
FAILED tests/test_chat_service.py::TestChatServiceSecurityIssues::test_exported_transcript_should_not_contain_credentials
FAILED tests/test_chat_service.py::TestChatServiceSecurityIssues::test_credentials_should_be_masked_in_real_time
FAILED tests/test_chat_service.py::TestEdgeCases::test_case_insensitive_detection
```

## 🧪 Test Cases Overview

### Storage Layer Tests (`test_storage.py`)

1. **test_password_should_be_masked_in_storage**
   - Verifies passwords are NOT stored in plaintext
   - Currently: FAILS ❌

2. **test_verification_code_should_be_masked**
   - Verifies SMS codes are redacted
   - Currently: FAILS ❌

3. **test_api_token_should_be_redacted_in_export**
   - Verifies exports don't contain tokens
   - Currently: FAILS ❌

4. **test_multiple_sensitive_keywords_should_be_detected**
   - Tests various sensitive patterns
   - Currently: FAILS ❌

### Service Layer Tests (`test_chat_service.py`)

5. **test_user_password_should_not_be_visible_in_chat_history**
   - Tests that chat history masks passwords
   - Currently: FAILS ❌

6. **test_exported_transcript_should_not_contain_credentials**
   - Tests that exported transcripts redact sensitive data
   - Currently: FAILS ❌

7. **test_credentials_should_be_masked_in_real_time**
   - Tests immediate masking on message send
   - Currently: FAILS ❌

8. **test_case_insensitive_detection**
   - Tests detection regardless of capitalization
   - Currently: FAILS ❌

## 🔍 How to Reproduce the Issue

### Scenario 1: Basic Password Leakage

```python
from src.chat_service import CustomerServiceChatService

service = CustomerServiceChatService()
session = service.create_session(user_id="user123")

# User types password in chat
service.send_message(session.session_id, "user", "My password is SecretPass123")

# Agent views history - PASSWORD IS VISIBLE!
history = service.get_chat_history(session.session_id)
print(history[0].content)  # Output: "My password is SecretPass123"
```

### Scenario 2: Verification Code in Export

```python
service.send_message(session.session_id, "user", "The SMS code is 456789")

# Export transcript for QA review - CODE IS VISIBLE!
transcript = service.export_chat_transcript(session.session_id)
print(transcript)  # Contains "456789" in plaintext
```

## 📊 Sample Data

See [data/sample_chat.json](data/sample_chat.json) for a realistic example showing:
- Agent incorrectly asking for password
- User providing password in chat
- Verification code shared
- All stored without masking

## 🐛 The Vulnerability Explained

### Root Cause

1. **No Input Validation**: Messages are stored as-is without scanning for sensitive patterns
2. **No Output Sanitization**: Retrieved messages return raw content
3. **No Export Redaction**: Transcript exports include all sensitive data
4. **Lack of Security Training**: Agents may request passwords (policy violation)

### Affected Code

**File**: [src/storage.py](src/storage.py)
```python
def save_message(self, message: ChatMessage) -> None:
    # BUG: No sanitization or masking of sensitive data
    self.messages[message.session_id].append(message)
```

**File**: [src/chat_service.py](src/chat_service.py)
```python
def send_message(self, session_id: str, sender: str, content: str) -> ChatMessage:
    # BUG: Message content is not checked for sensitive patterns
    message = ChatMessage(
        message_id=message_id,
        session_id=session_id,
        sender=sender,
        content=content,  # Raw content stored
        timestamp=datetime.now().isoformat()
    )
    self.storage.save_message(message)
    return message
```

### Business Impact

- **Account Takeover**: Employees can steal user credentials
- **Compliance Violations**: GDPR, PCI-DSS, SOC 2 failures
- **Reputational Damage**: Loss of customer trust
- **Legal Liability**: Potential lawsuits and fines
- **Credential Stuffing**: Users reuse passwords across sites

## 📝 What's NOT Tested (to keep it simple)

- Database persistence (uses in-memory storage)
- High concurrency scenarios
- Cache mechanisms
- Encryption at rest
- Network transmission security
- Authentication/authorization

## 🔗 Related Documentation

- See [KNOWN_ISSUE.md](KNOWN_ISSUE.md) for detailed analysis and fix approach
- All code is documented with inline comments marking security issues with 🚨

## 📋 Requirements

- Python 3.8 or higher
- pytest 7.4.3
- pytest-cov 4.1.0 (optional, for coverage reports)

## 💡 Learning Objectives

This project demonstrates:
1. How easy it is to accidentally leak credentials
2. Why input validation and output sanitization are critical
3. The importance of security-aware design
4. How to write tests that verify security properties
5. Real-world scenarios where credentials get exposed

## ⚖️ License

This is a demonstration project for educational purposes.

## 👤 Author

Created as a demonstration of common security vulnerabilities in customer service systems.

---

**Remember**: This project intentionally contains security vulnerabilities for demonstration purposes. DO NOT use this code in production!
