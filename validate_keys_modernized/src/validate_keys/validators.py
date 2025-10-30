"""Validation functions for different API services."""

import json
import logging
import os
import subprocess
from dataclasses import dataclass
from typing import Any, Optional

import requests

from .config import SERVICE_PATTERNS
from .utils import decode_aws_account_from_keyid, detect_honeytoken, redact_token

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """Result of a key validation attempt."""
    service: str
    key: str  # Redacted
    valid: bool
    info: Any
    account_id: Optional[str] = None
    honey_warnings: Optional[list[str]] = None
    status_code: Optional[int] = None


def validate_slack_webhook(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Slack webhook URL."""
    res = ValidationResult(service="slack_webhook", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        r = requests.post(key, json={"text": ""}, timeout=10)
        res.status_code = r.status_code
        if r.status_code == 200 and ("missing_text" in r.text or "ok" in r.text or len(r.text) > 0):
            res.valid = True
            res.info = r.text.strip()[:200]
        else:
            res.info = r.text.strip()[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_slack_token(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Slack API token."""
    res = ValidationResult(service="slack_token", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        r = requests.post("https://slack.com/api/auth.test", params={"token": key}, timeout=10)
        res.status_code = r.status_code
        js = r.json()
        res.info = {"ok": js.get("ok"), "team": js.get("team")}
        if js.get("ok"):
            res.valid = True
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_github_pat(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a GitHub Personal Access Token."""
    res = ValidationResult(service="github", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        r = requests.get("https://api.github.com/user", headers={"Authorization": f"token {key}"}, timeout=10)
        res.status_code = r.status_code
        if r.status_code == 200:
            js = r.json()
            res.valid = True
            res.info = {"login": js.get("login"), "id": js.get("id")}
        else:
            res.info = r.text[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_stripe_secret(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Stripe secret key."""
    res = ValidationResult(service="stripe", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        r = requests.get("https://api.stripe.com/v1/charges", auth=(key, ""), timeout=10)
        res.status_code = r.status_code
        if r.status_code == 200:
            res.valid = True
            try:
                js = r.json()
                res.info = {"object": js.get("object")}
            except Exception:
                res.info = r.text[:200]
        else:
            res.info = r.text[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_twilio(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Twilio Account SID."""
    res = ValidationResult(service="twilio", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    auth_token = os.environ.get("TWILIO_AUTH_TOKEN")
    if not auth_token:
        res.info = "no TWILIO_AUTH_TOKEN env var provided; skip network check"
        return res
    try:
        url = f"https://api.twilio.com/2010-04-01/Accounts.json"
        r = requests.get(url, auth=(key, auth_token), timeout=10)
        res.status_code = r.status_code
        if r.status_code == 200:
            res.valid = True
            res.info = "accounts listed"
        else:
            res.info = r.text[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_dropbox(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Dropbox access token."""
    res = ValidationResult(service="dropbox", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        r = requests.post(
            "https://api.dropboxapi.com/2/users/get_current_account",
            headers={"Authorization": f"Bearer {key}"},
            timeout=10
        )
        res.status_code = r.status_code
        if r.status_code == 200:
            res.valid = True
            js = r.json()
            res.info = {"name": js.get("name")}
        else:
            res.info = r.text[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_google_api_key(key: str, dry_run: bool = True) -> ValidationResult:
    """Validate a Google API key."""
    res = ValidationResult(service="gcp_api_key", key=redact_token(key), valid=False, info=None)
    if dry_run:
        res.info = "dry-run"
        return res
    try:
        url = "https://maps.googleapis.com/maps/api/staticmap"
        params = {"center": "45,10", "zoom": "7", "size": "200x200", "key": key}
        r = requests.get(url, params=params, timeout=10)
        res.status_code = r.status_code
        if r.status_code == 200:
            res.valid = True
            res.info = f"content-type: {r.headers.get('Content-Type')}"
        else:
            res.info = r.text[:200]
    except Exception as e:
        res.info = f"error: {e}"
    return res


def validate_aws_keypair(
    access_key: str,
    secret_key: Optional[str] = None,
    session_token: Optional[str] = None,
    dry_run: bool = True
) -> ValidationResult:
    """Validate AWS access key pair using STS."""
    res = ValidationResult(service="aws", key=redact_token(access_key), valid=False, info=None)
    acct = decode_aws_account_from_keyid(access_key)
    if acct:
        res.account_id = acct
        res.honey_warnings = detect_honeytoken(access_key, acct)
    if dry_run:
        res.info = f"dry-run; account_id_guess={acct or 'unknown'}"
        return res
    if not secret_key:
        res.info = "no secret key provided - cannot validate via STS"
        return res
    try:
        subprocess.run(["aws", "--version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        env = os.environ.copy()
        env["AWS_ACCESS_KEY_ID"] = access_key
        env["AWS_SECRET_ACCESS_KEY"] = secret_key
        if session_token:
            env["AWS_SESSION_TOKEN"] = session_token
        proc = subprocess.run(
            ["aws", "sts", "get-caller-identity", "--output", "json"],
            env=env,
            capture_output=True,
            text=True,
            timeout=15
        )
        if proc.returncode == 0:
            js = json.loads(proc.stdout)
            res.valid = True
            res.info = {"Account": js.get("Account"), "Arn": js.get("Arn")}
            res.account_id = js.get("Account") or res.account_id
        else:
            res.info = {"error": proc.stderr.strip()[:500]}
    except FileNotFoundError:
        res.info = "aws cli not found; install awscli or run in dry-run mode"
    except Exception as e:
        res.info = f"error: {e}"
    return res


def dispatch_validation(key: str, run: bool = False) -> ValidationResult:
    """
    Dispatch key to appropriate validator based on pattern matching.

    Args:
        key: The key to validate.
        run: Whether to perform actual network checks.

    Returns:
        ValidationResult for the key.
    """
    trimmed = key.strip()
    for service, pattern in SERVICE_PATTERNS.items():
        if pattern.match(trimmed):
            if service == "slack_webhook":
                return validate_slack_webhook(trimmed, dry_run=not run)
            elif service == "slack_token":
                return validate_slack_token(trimmed, dry_run=not run)
            elif service == "github_pat":
                return validate_github_pat(trimmed, dry_run=not run)
            elif service == "stripe_secret":
                return validate_stripe_secret(trimmed, dry_run=not run)
            elif service == "twilio_sid":
                return validate_twilio(trimmed, dry_run=not run)
            elif service == "dropbox_token":
                return validate_dropbox(trimmed, dry_run=not run)
            elif service == "gcp_api_key":
                return validate_google_api_key(trimmed, dry_run=not run)
            elif service == "google_oauth":
                return ValidationResult(
                    service="google_oauth",
                    key=redact_token(trimmed),
                    valid=False,
                    info="token format detected; use tokeninfo endpoint (dry-run)"
                )
            elif service == "aws_access_key":
                parts = trimmed.split(":")
                access_key = parts[0]
                secret = parts[1] if len(parts) > 1 else None
                session = parts[2] if len(parts) > 2 else None
                return validate_aws_keypair(access_key, secret, session, dry_run=not run)
    return ValidationResult(
        service="unknown",
        key=redact_token(trimmed),
        valid=False,
        info="no validator for this prefix"
    )
