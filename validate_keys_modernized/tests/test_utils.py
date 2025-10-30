"""Tests for utility functions."""

import pytest

from validate_keys.utils import decode_aws_account_from_keyid, detect_honeytoken, redact_token


class TestRedactToken:
    """Test token redaction."""

    def test_redact_normal_token(self):
        """Test redaction of a normal-length token."""
        token = "AKIAIOSFODNN7EXAMPLE"
        redacted = redact_token(token, keep=6)
        assert redacted == "AKIAIO...MPLE"

    def test_redact_short_token(self):
        """Test redaction of a short token."""
        token = "short"
        redacted = redact_token(token, keep=2)
        assert redacted == "sh...rt"

    def test_redact_empty_token(self):
        """Test redaction of an empty token."""
        token = ""
        redacted = redact_token(token)
        assert redacted == ""


class TestDecodeAwsAccount:
    """Test AWS account decoding."""

    def test_valid_keyid(self):
        """Test decoding a valid AWS key ID."""
        keyid = "AKIAIOSFODNN7EXAMPLE"
        account = decode_aws_account_from_keyid(keyid)
        assert account == "123456789012"  # Known test value

    def test_invalid_keyid(self):
        """Test decoding an invalid key ID."""
        keyid = "INVALID"
        account = decode_aws_account_from_keyid(keyid)
        assert account is None


class TestDetectHoneytoken:
    """Test honeytoken detection."""

    def test_honeytoken_in_token(self):
        """Test detection of honeytoken strings in token."""
        token = "AKIAIOSFODNN7canarytokenEXAMPLE"
        warnings = detect_honeytoken(token)
        assert "canarytoken" in warnings

    def test_honeytoken_in_account(self):
        """Test detection of honeytoken strings in account ID."""
        token = "AKIAIOSFODNN7EXAMPLE"
        account = "123456789canarytokens"
        warnings = detect_honeytoken(token, account)
        assert "canarytokens" in warnings

    def test_no_honeytoken(self):
        """Test when no honeytokens are present."""
        token = "AKIAIOSFODNN7EXAMPLE"
        warnings = detect_honeytoken(token)
        assert warnings == []
