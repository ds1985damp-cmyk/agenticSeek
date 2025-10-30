"""Utility functions for the API key validator."""

import base64
import binascii
import logging
from typing import Optional

from .config import HONEY_STRINGS

logger = logging.getLogger(__name__)


def redact_token(token: str, keep: int = 6) -> str:
    """
    Redact a token for safe logging, keeping only the first and last few characters.

    Args:
        token: The token to redact.
        keep: Number of characters to keep at start and end.

    Returns:
        Redacted token string.
    """
    if not token:
        return token
    if len(token) <= keep * 2:
        return token[:keep] + "..." + token[-keep:]
    return token[:keep] + "..." + token[-keep:]


def decode_aws_account_from_keyid(keyid: str) -> Optional[str]:
    """
    Decode possible AWS account ID from access key ID using base32 decoding heuristic.

    This is based on public writeups about AWS key structure.

    Args:
        keyid: AWS access key ID.

    Returns:
        Possible account ID as string, or None if decoding fails.
    """
    try:
        trimmed = keyid[4:]  # Remove prefix like 'AKIA'
        b = trimmed.upper()
        padding = (-len(b)) % 8
        b += "=" * padding
        decoded = base64.b32decode(b)
        y = decoded[0:6]
        z = int.from_bytes(y, byteorder="big", signed=False)
        mask = int.from_bytes(binascii.unhexlify(b"7fffffffff80"), byteorder="big", signed=False)
        e = (z & mask) >> 7
        return f"{e:012d}"
    except Exception as e:
        logger.debug(f"Failed to decode AWS account from keyid {redact_token(keyid)}: {e}")
        return None


def detect_honeytoken(token: str, account_id: Optional[str] = None) -> list[str]:
    """
    Detect potential honeytokens based on known strings.

    Args:
        token: The token to check.
        account_id: Optional account ID to check.

    Returns:
        List of matched honeytoken strings.
    """
    warnings = []
    for honey in HONEY_STRINGS:
        if honey.lower() in token.lower() or (account_id and honey.lower() in account_id.lower()):
            warnings.append(honey)
    return warnings
