"""Tests for validator functions."""

import pytest
from unittest.mock import Mock, patch

from validate_keys.validators import ValidationResult, dispatch_validation


class TestDispatchValidation:
    """Test key dispatching to validators."""

    def test_dispatch_aws_key(self):
        """Test dispatching AWS key."""
        key = "AKIAIOSFODNN7EXAMPLE"
        result = dispatch_validation(key, run=False)
        assert result.service == "aws"
        assert result.valid is False
        assert "dry-run" in result.info

    def test_dispatch_unknown_key(self):
        """Test dispatching unknown key."""
        key = "UNKNOWNKEY"
        result = dispatch_validation(key, run=False)
        assert result.service == "unknown"
        assert result.valid is False
        assert "no validator" in result.info


class TestValidationResult:
    """Test ValidationResult dataclass."""

    def test_result_creation(self):
        """Test creating a ValidationResult."""
        result = ValidationResult(
            service="test",
            key="redacted_key",
            valid=True,
            info="success"
        )
        assert result.service == "test"
        assert result.valid is True
        assert result.info == "success"


class TestValidateSlackWebhook:
    """Test Slack webhook validation."""

    @patch("validate_keys.validators.requests.post")
    def test_dry_run(self, mock_post):
        """Test dry-run mode."""
        from validate_keys.validators import validate_slack_webhook
        result = validate_slack_webhook("https://hooks.slack.com/test", dry_run=True)
        assert result.valid is False
        assert result.info == "dry-run"
        mock_post.assert_not_called()

    @patch("validate_keys.validators.requests.post")
    def test_successful_validation(self, mock_post):
        """Test successful webhook validation."""
        from validate_keys.validators import validate_slack_webhook
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "ok"
        mock_post.return_value = mock_response

        result = validate_slack_webhook("https://hooks.slack.com/test", dry_run=False)
        assert result.valid is True
        assert result.status_code == 200
        mock_post.assert_called_once()


class TestValidateGithubPat:
    """Test GitHub PAT validation."""

    @patch("validate_keys.validators.requests.get")
    def test_dry_run(self, mock_get):
        """Test dry-run mode."""
        from validate_keys.validators import validate_github_pat
        result = validate_github_pat("ghp_test", dry_run=True)
        assert result.valid is False
        assert result.info == "dry-run"
        mock_get.assert_not_called()

    @patch("validate_keys.validators.requests.get")
    def test_successful_validation(self, mock_get):
        """Test successful PAT validation."""
        from validate_keys.validators import validate_github_pat
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"login": "testuser", "id": 123}
        mock_get.return_value = mock_response

        result = validate_github_pat("ghp_test", dry_run=False)
        assert result.valid is True
        assert result.status_code == 200
        assert result.info["login"] == "testuser"
        mock_get.assert_called_once()
