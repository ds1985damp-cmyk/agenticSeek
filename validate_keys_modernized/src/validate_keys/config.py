"""Configuration constants for the API key validator."""

import re
from typing import Dict

# Rate limiting and output defaults
DEFAULT_RATE_LIMIT = 1.0  # seconds between requests
DEFAULT_SUMMARY_LOG = "validate_keys_summary.log"
DEFAULT_REDACT_KEEP = 6

# Honeytoken detection strings
HONEY_STRINGS = ["canarytokens", "canarytoken", "SpaceCrab", "SpaceSiren", "honeytoken"]

# Service-specific regex patterns for key detection
SERVICE_PATTERNS: Dict[str, re.Pattern[str]] = {
    "aws_access_key": re.compile(r"^(AKIA|ASIA|A3T)[A-Z0-9]{16}"),
    "gcp_api_key": re.compile(r"^AIza[0-9A-Za-z-]{35}$"),
    "google_oauth": re.compile(r"^ya29.[A-Za-z0-9-.]+$"),
    "slack_token": re.compile(r"^xox[bp]-[A-Za-z0-9-]+"),
    "slack_webhook": re.compile(r"^https://hooks.slack.com/services/"),
    "stripe_secret": re.compile(r"^sk(live|test)[A-Za-z0-9]{24,}$"),
    "github_pat": re.compile(r"^(ghp|gho|ghu)[A-Za-z0-9]{36,}$"),
    "twilio_sid": re.compile(r"^AC[0-9a-fA-F]{32}$"),
    "dropbox_token": re.compile(r"^[A-Za-z0-9-_]{50,}$"),  # heuristic
}
