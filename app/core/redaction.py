from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Pattern
from enum import Enum


class RedactionCategory(str, Enum):
    API_KEY = "api_key"
    TOKEN = "token"
    PASSWORD = "password"
    SECRET = "secret"
    AUTH_HEADER = "auth_header"
    RECOVERY_CODE = "recovery_code"
    PAYMENT_INFO = "payment_info"
    PII_EMAIL = "pii_email"
    PII_PHONE = "pii_phone"
    PII_SSN = "pii_ssn"
    PRIVATE_KEY = "private_key"
    DATABASE_URL = "database_url"


@dataclass
class RedactionPattern:
    category: RedactionCategory
    pattern: Pattern
    replacement: str
    description: str


PATTERNS: List[RedactionPattern] = [
    # OpenRouter API keys
    RedactionPattern(
        RedactionCategory.API_KEY,
        re.compile(r'sk-or-v1-[a-zA-Z0-9]{64,}'),
        'sk-or-v1-***REDACTED***',
        "OpenRouter API key",
    ),
    # Generic API key patterns
    RedactionPattern(
        RedactionCategory.API_KEY,
        re.compile(r'(?i)(api[_-]?key|apikey)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?'),
        r'\1: "***REDACTED***"',
        "Generic API key",
    ),
    # Bearer tokens and token: value patterns
    RedactionPattern(
        RedactionCategory.TOKEN,
        re.compile(r'(?i)(bearer)\s+([a-zA-Z0-9_\-\.]{20,})'),
        r'\1 ***REDACTED***',
        "Bearer token",
    ),
    # Token key=value patterns
    RedactionPattern(
        RedactionCategory.TOKEN,
        re.compile(r'(?i)(token)\s*[:=]\s*["\']?([a-zA-Z0-9_\-\.]{10,})["\']?'),
        r'\1: "***REDACTED***"',
        "Token value",
    ),
    # GitHub-style personal access tokens
    RedactionPattern(
        RedactionCategory.TOKEN,
        re.compile(r'\b(ghp_|gho_|ghu_|ghs_|ghr_)[a-zA-Z0-9]{36,}\b'),
        '***REDACTED_GITHUB_TOKEN***',
        "GitHub personal access token",
    ),
    # Authorization headers
    RedactionPattern(
        RedactionCategory.AUTH_HEADER,
        re.compile(r'(?i)(authorization|x-api-key|x-auth-token)\s*[:=]\s*["\']?([^"\'\s]{10,})["\']?'),
        r'\1: "***REDACTED***"',
        "Auth header",
    ),
    # Basic auth credentials (Authorization: Basic base64)
    RedactionPattern(
        RedactionCategory.AUTH_HEADER,
        re.compile(r'(?i)authorization\s*:\s*basic\s+([a-zA-Z0-9+/=]{10,})'),
        r'Authorization: Basic ***REDACTED***',
        "Basic auth",
    ),
    # Passwords in config
    RedactionPattern(
        RedactionCategory.PASSWORD,
        re.compile(r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']?([^"\'\s]{4,})["\']?'),
        r'\1: "***REDACTED***"',
        "Password",
    ),
    # Generic secrets
    RedactionPattern(
        RedactionCategory.SECRET,
        re.compile(r'(?i)(secret|access[_-]?token|refresh[_-]?token)\s*[:=]\s*["\']?([^"\'\s]{10,})["\']?'),
        r'\1: "***REDACTED***"',
        "Secret",
    ),
    # Standalone high-entropy strings (likely secrets) - 20+ chars alphanumeric
    RedactionPattern(
        RedactionCategory.SECRET,
        re.compile(r'(?<![a-zA-Z0-9_\-])([a-zA-Z0-9]{20,})(?![a-zA-Z0-9_\-])'),
        '***REDACTED_SECRET***',
        "Standalone high-entropy secret",
    ),
    # Recovery codes
    RedactionPattern(
        RedactionCategory.RECOVERY_CODE,
        re.compile(r'(?i)recovery[_-]?code\s*[:=]\s*["\']?([a-zA-Z0-9]{8,})["\']?'),
        r'recovery_code: "***REDACTED***"',
        "Recovery code",
    ),
    # Credit card numbers (basic)
    RedactionPattern(
        RedactionCategory.PAYMENT_INFO,
        re.compile(r'\b(?:\d[ -]*?){13,16}\b'),
        '***REDACTED_CARD***',
        "Credit card number",
    ),
    # Email addresses (PII)
    RedactionPattern(
        RedactionCategory.PII_EMAIL,
        re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
        '***REDACTED_EMAIL***',
        "Email address",
    ),
    # Phone numbers (basic)
    RedactionPattern(
        RedactionCategory.PII_PHONE,
        re.compile(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'),
        '***REDACTED_PHONE***',
        "Phone number",
    ),
    # SSN (US)
    RedactionPattern(
        RedactionCategory.PII_SSN,
        re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
        '***REDACTED_SSN***',
        "Social Security Number",
    ),
    # Private keys
    RedactionPattern(
        RedactionCategory.PRIVATE_KEY,
        re.compile(r'-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----'),
        '-----BEGIN PRIVATE KEY-----\n***REDACTED***\n-----END PRIVATE KEY-----',
        "Private key",
    ),
    # Database URLs with credentials
    RedactionPattern(
        RedactionCategory.DATABASE_URL,
        re.compile(r'(\w+://)([^:]+):([^@]+)@'),
        r'\1***REDACTED***:***REDACTED***@',
        "Database URL credentials",
    ),
]


class RedactionResult:
    def __init__(self, original: str, redacted: str, matches: List[Dict[str, Any]]):
        self.original = original
        self.redacted = redacted
        self.matches = matches
        self.has_redactions = len(matches) > 0

    def __bool__(self) -> bool:
        return self.has_redactions


class Redactor:
    def __init__(self, custom_patterns: Optional[List[RedactionPattern]] = None):
        self.patterns = PATTERNS + (custom_patterns or [])

    def redact(self, text: str, context: Optional[str] = None) -> RedactionResult:
        if not text:
            return RedactionResult(text, text, [])

        matches = []
        redacted = text

        for pattern in self.patterns:
            for match in pattern.pattern.finditer(redacted):
                start, end = match.span()
                matched_text = match.group(0)
                replacement = match.expand(pattern.replacement) if callable(pattern.replacement) else pattern.replacement

                matches.append({
                    "category": pattern.category.value,
                    "description": pattern.description,
                    "start": start,
                    "end": end,
                    "matched_length": len(matched_text),
                })

            redacted = pattern.pattern.sub(pattern.replacement, redacted)

        return RedactionResult(text, redacted, matches)

    def redact_dict(self, data: Dict[str, Any], context: Optional[str] = None) -> Dict[str, Any]:
        if not isinstance(data, dict):
            return data

        result = {}
        SENSITIVE_KEYS = {"password", "secret", "api_key", "token", "auth_key", "credential",
                           "database_password", "db_password", "db_pass", "passwd", "pwd"}

        for key, value in data.items():
            key_lower = key.lower()
            if isinstance(value, str):
                # If key is sensitive, redact the value regardless of pattern match
                if key_lower in SENSITIVE_KEYS:
                    result[key] = f"***REDACTED:{key_lower}***"
                else:
                    result[key] = self.redact(value, context).redacted
            elif isinstance(value, dict):
                result[key] = self.redact_dict(value, context)
            elif isinstance(value, list):
                result[key] = [
                    self.redact_dict(item, context) if isinstance(item, dict)
                    else self.redact(item, context).redacted if isinstance(item, str)
                    else item
                    for item in value
                ]
            else:
                result[key] = value
        return result


DEFAULT_REDACTOR = Redactor()


def redact_text(text: str, context: Optional[str] = None) -> RedactionResult:
    return DEFAULT_REDACTOR.redact(text, context)


def redact_dict(data: Dict[str, Any], context: Optional[str] = None) -> Dict[str, Any]:
    return DEFAULT_REDACTOR.redact_dict(data, context)


def redact_before_storage(data: Any, context: str = "storage") -> Any:
    if isinstance(data, str):
        return redact_text(data, context).redacted
    elif isinstance(data, dict):
        return redact_dict(data, context)
    elif isinstance(data, list):
        return [redact_before_storage(item, context) for item in data]
    return data


def redact_before_external(data: Any, provider: str = "external") -> Any:
    return redact_before_storage(data, f"external_{provider}")