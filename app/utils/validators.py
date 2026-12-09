"""Input validation, URL checks, score bounds, and slug generation."""

import re
from urllib.parse import urlparse


def slugify_text(text: str, fallback: str = "item") -> str:
    """Convert arbitrary text into a clean lowercase URL slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").strip().lower()).strip("-")
    return cleaned or fallback


def unique_slug(model_cls, text: str, existing_id: int = None) -> str:
    """Generate a unique slug for a SQLAlchemy model having a `slug` column."""
    base = slugify_text(text)
    candidate = base
    counter = 2
    while True:
        query = model_cls.query.filter_by(slug=candidate)
        if existing_id is not None:
            query = query.filter(model_cls.id != existing_id)
        if not query.first():
            return candidate
        candidate = f"{base}-{counter}"
        counter += 1


def validate_url(url: str) -> bool:
    """Validate that an optional URL uses http or https scheme."""
    if not url or not url.strip():
        return True
    parsed = urlparse(url.strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """Return True if filename carries an allowed extension."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


def validate_score_bounds(value: float, max_value: float) -> float:
    """Clamp awarded score strictly between 0 and max_value."""
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(numeric, float(max_value)))



def sanitize_csv_cell(value) -> str:
    """Neutralize spreadsheet formula triggers (=, +, -, @, tab, CR) in exported CSV cells."""
    if value is None:
        return ""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text



def normalize_github_url(raw_url: str) -> str:
    """Normalize https://github.com URLs cleanly by trimming whitespace and trailing slashes."""
    if not raw_url:
        return ""
    cleaned = raw_url.strip().rstrip("/")
    if not validate_url(cleaned):
        return ""
    return cleaned
