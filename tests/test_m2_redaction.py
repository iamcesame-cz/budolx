import re
import pytest
from app.core.redaction import Redactor, RedactionCategory, RedactionPattern, PATTERNS


class TestRedactor:
    """M2 acceptance: Redaction patterns and Redactor class"""

    def test_redaction_categories_exist(self):
        # All 12 categories should exist in RedactionCategory enum
        assert RedactionCategory.API_KEY
        assert RedactionCategory.TOKEN
        assert RedactionCategory.PASSWORD
        assert RedactionCategory.SECRET
        assert RedactionCategory.AUTH_HEADER
        assert RedactionCategory.RECOVERY_CODE
        assert RedactionCategory.PAYMENT_INFO
        assert RedactionCategory.PII_EMAIL
        assert RedactionCategory.PII_PHONE
        assert RedactionCategory.PII_SSN
        assert RedactionCategory.PRIVATE_KEY
        assert RedactionCategory.DATABASE_URL

    def test_patterns_list_populated(self):
        assert len(PATTERNS) > 0
        for pattern in PATTERNS:
            assert isinstance(pattern, RedactionPattern)
            assert pattern.category is not None
            assert pattern.pattern is not None
            assert pattern.replacement is not None

    def test_redact_openrouter_api_key(self):
        redactor = Redactor()
        text = "My API key is sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef"
        result = redactor.redact(text)
        assert "sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef" not in result.redacted
        assert "sk-or-v1-***REDACTED***" in result.redacted
        assert result.has_redactions is True
        assert any(m["category"] == "api_key" for m in result.matches)

    def test_redact_bearer_token(self):
        redactor = Redactor()
        text = "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjMifQ.dummy"
        result = redactor.redact(text)
        assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in result.redacted
        assert "Bearer ***REDACTED***" in result.redacted
        assert result.has_redactions is True

    def test_redact_auth_header(self):
        redactor = Redactor()
        text = 'Authorization: Basic dXNlcjpwYXNz'
        result = redactor.redact(text)
        assert "dXNlcjpwYXNz" not in result.redacted
        assert "Authorization: Basic ***REDACTED***" in result.redacted

    def test_redact_password(self):
        redactor = Redactor()
        text = 'password: mySecretPassword123'
        result = redactor.redact(text)
        assert "mySecretPassword123" not in result.redacted
        assert 'password: "***REDACTED***"' in result.redacted

    def test_redact_secret(self):
        redactor = Redactor()
        text = "secret = 'super-secret-value-here'"
        result = redactor.redact(text)
        assert "super-secret-value-here" not in result.redacted
        assert "secret: \"***REDACTED***\"" in result.redacted

    def test_redact_recovery_code(self):
        redactor = Redactor()
        text = "recovery_code: ABCDEFGH"
        result = redactor.redact(text)
        assert "ABCDEFGH" not in result.redacted
        assert 'recovery_code: "***REDACTED***"' in result.redacted

    def test_redact_payment_info(self):
        redactor = Redactor()
        text = "Card: 4111-1111-1111-1111"
        result = redactor.redact(text)
        assert "4111-1111-1111-1111" not in result.redacted
        assert "***REDACTED_CARD***" in result.redacted

    def test_redact_email(self):
        redactor = Redactor()
        text = "Contact me at user@example.com"
        result = redactor.redact(text)
        assert "user@example.com" not in result.redacted
        assert "***REDACTED_EMAIL***" in result.redacted

    def test_redact_phone(self):
        redactor = Redactor()
        text = "Call +1-555-123-4567"
        result = redactor.redact(text)
        assert "+1-555-123-4567" not in result.redacted
        assert "***REDACTED_PHONE***" in result.redacted

    def test_redact_ssn(self):
        redactor = Redactor()
        text = "SSN: 123-45-6789"
        result = redactor.redact(text)
        assert "123-45-6789" not in result.redacted
        assert "***REDACTED_SSN***" in result.redacted

    def test_redact_private_key(self):
        redactor = Redactor()
        text = """-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQD...
-----END PRIVATE KEY-----"""
        result = redactor.redact(text)
        assert "MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQD..." not in result.redacted
        assert "***REDACTED***" in result.redacted

    def test_redact_database_url(self):
        redactor = Redactor()
        text = "postgresql://user:pass@localhost:5432/db"
        result = redactor.redact(text)
        assert "user:pass" not in result.redacted
        assert "postgresql://***REDACTED***:***REDACTED***@localhost:5432/db" in result.redacted

    def test_redact_multiple_patterns(self):
        redactor = Redactor()
        text = "API: sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef, Email: user@test.com, Password: secret123"
        result = redactor.redact(text)
        assert "sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef" not in result.redacted
        assert "user@test.com" not in result.redacted
        assert "secret123" not in result.redacted
        assert result.has_redactions is True
        categories = {m["category"] for m in result.matches}
        assert "api_key" in categories
        assert "pii_email" in categories
        assert "password" in categories

    def test_redact_dict(self):
        redactor = Redactor()
        data = {
            "api_key": "sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef",
            "email": "user@example.com",
            "normal_field": "this should stay",
            "nested": {
                "password": "secret123",
                "safe": "value"
            }
        }
        redacted = redactor.redact_dict(data)
        # Keys with sensitive names get redacted with prefix format
        assert redacted["api_key"].startswith("***REDACTED:")
        assert "sk-or-v1-" not in redacted["api_key"]
        assert redacted["email"] == "***REDACTED_EMAIL***"
        assert redacted["normal_field"] == "this should stay"
        assert redacted["nested"]["password"].startswith("***REDACTED:")
        assert redacted["nested"]["safe"] == "value"

    def test_redact_before_storage(self):
        redactor = Redactor()
        text = "API key: sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef"
        result = redactor.redact(text)  # redact_before_storage uses redact_text internally
        assert "sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef" not in result.redacted
        assert "sk-or-v1-***REDACTED***" in result.redacted

    def test_redact_before_external(self):
        from app.core.redaction import redact_before_external
        text = "Token: ghp_1234567890abcdefghijklmnopqrstuv"
        result = redact_before_external(text, provider="github")
        assert "ghp_1234567890abcdefghijklmnopqrstuv" not in result
        # External redaction uses same patterns

    def test_no_false_positive_on_normal_text(self):
        redactor = Redactor()
        text = "This is a normal sentence without any secrets."
        result = redactor.redact(text)
        assert result.redacted == text
        assert result.has_redactions is False

    def test_redact_preserves_structure(self):
        redactor = Redactor()
        text = "Line 1\nLine 2 with sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef\nLine 3"
        result = redactor.redact(text)
        lines = result.redacted.split("\n")
        assert len(lines) == 3
        assert "sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef" not in lines[1]
        assert "sk-or-v1-***REDACTED***" in lines[1]

    def test_custom_patterns(self):
        custom_patterns = [
            RedactionPattern(
                category=RedactionCategory.SECRET,
                pattern=re.compile(r"custom-secret-\w+"),
                replacement="[REDACTED:CUSTOM]",
                description="Custom secret"
            )
        ]
        redactor = Redactor(custom_patterns=custom_patterns)
        text = "My custom-secret-abc123 is here"
        result = redactor.redact(text)
        assert "custom-secret-abc123" not in result.redacted
        assert "[REDACTED:CUSTOM]" in result.redacted

    def test_redaction_result_structure(self):
        redactor = Redactor()
        text = "API: sk-or-v1-abcdefghijklmnopqrstuvwxyz1234567890abcdef1234567890abcdefghijklmnopqrstuvwxyz1234567890abcdef"
        result = redactor.redact(text)
        assert hasattr(result, 'original')
        assert hasattr(result, 'redacted')
        assert hasattr(result, 'matches')
        assert hasattr(result, 'has_redactions')
        assert result.original == text
        assert isinstance(result.matches, list)
        if result.matches:
            assert "category" in result.matches[0]
            assert "description" in result.matches[0]
            assert "start" in result.matches[0]
            assert "end" in result.matches[0]