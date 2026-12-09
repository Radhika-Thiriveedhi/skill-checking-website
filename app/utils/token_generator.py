"""Cryptographic tokens and unique human-readable verification codes."""

import secrets
import re
import string
from datetime import datetime, timezone
from flask import current_app
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer


def _random_block(length: int = 5) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def generate_verification_code(skill_slug: str = "SKL") -> str:
    """Generate a unique verifiable skill ID such as SPV-2026-PYT-7K9A2."""
    year = datetime.now(timezone.utc).year
    prefix = "".join(ch for ch in skill_slug.upper() if ch.isalnum())[:3] or "SKL"
    return f"SPV-{year}-{prefix}-{_random_block(5)}"


def generate_certificate_code(skill_slug: str = "SKL") -> str:
    """Generate a unique public certificate verification ID such as SP-2026-PYT-4M8Q."""
    year = datetime.now(timezone.utc).year
    prefix = "".join(ch for ch in skill_slug.upper() if ch.isalnum())[:3] or "SKL"
    return f"SP-{year}-{prefix}-{_random_block(4)}"


def generate_reset_token(email: str) -> str:
    """Create a time-limited password reset token."""
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps(email, salt="skillproof-password-reset")


def verify_reset_token(token: str, max_age: int = 3600):
    """Validate reset token and return email if valid, else None."""
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        return serializer.loads(token, salt="skillproof-password-reset", max_age=max_age)
    except (BadSignature, SignatureExpired):
        return None



def is_valid_verification_code_format(code: str) -> bool:
    """Validate structured SkillProof verification and certificate ID prefixes."""
    clean = (code or "").strip().upper()
    return bool(re.match(r"^(SPV|SP)-\d{4}-[A-Z0-9]{2,4}-[A-Z0-9]{4,5}$", clean))


def mask_email_for_display(email: str) -> str:
    """Mask middle characters of email local-part while retaining domain visibility."""
    clean = (email or "").strip()
    if "@" not in clean:
        return clean
    local, domain = clean.split("@", 1)
    if len(local) <= 2:
        masked_local = local[0] + "*" * max(1, len(local) - 1)
    else:
        masked_local = local[:2] + "*" * (len(local) - 2)
    return f"{masked_local}@{domain}"
