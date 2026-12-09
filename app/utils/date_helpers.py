"""Date and time helper utilities using consistent UTC naive timestamps."""

from datetime import datetime, timedelta, timezone
from typing import Optional


def utc_now() -> datetime:
    """Return current UTC datetime without tzinfo for clean SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def format_date(dt: Optional[datetime], default: str = "—") -> str:
    """Format a datetime as a concise human-readable date."""
    if not dt:
        return default
    return dt.strftime("%b %d, %Y")


def format_datetime(dt: Optional[datetime], default: str = "—") -> str:
    """Format a datetime with date and 24h time."""
    if not dt:
        return default
    return dt.strftime("%b %d, %Y · %H:%M")


def time_ago(dt: Optional[datetime]) -> str:
    """Return relative human-friendly elapsed time string."""
    if not dt:
        return "Just now"
    diff = utc_now() - dt
    seconds = max(0, int(diff.total_seconds()))
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        mins = seconds // 60
        return f"{mins}m ago"
    if seconds < 86400:
        hrs = seconds // 3600
        return f"{hrs}h ago"
    days = seconds // 86400
    if days < 30:
        return f"{days}d ago"
    return dt.strftime("%b %d, %Y")


def parse_date_input(value: Optional[str]) -> Optional[datetime]:
    """Parse YYYY-MM-DD form date input safely into datetime."""
    if not value or not value.strip():
        return None
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d")
    except ValueError:
        return None


def add_days(days: int) -> datetime:
    """Return UTC datetime offset by given number of days."""
    return utc_now() + timedelta(days=days)



def is_within_window(dt: Optional[datetime], days: int, now: Optional[datetime] = None) -> bool:
    """Return True when timestamp lies within `days` prior to reference `now`."""
    if dt is None:
        return False
    ref = now or utc_now()
    return max(0, (ref - dt).days) <= max(0, int(days))


def minutes_remaining(expires_at: Optional[datetime], now: Optional[datetime] = None) -> int:
    """Compute whole remaining minutes before expiry timestamp (never negative)."""
    if expires_at is None:
        return 0
    ref = now or utc_now()
    secs = max(0, int((expires_at - ref).total_seconds()))
    return (secs + 59) // 60 if secs > 0 else 0



def format_iso_utc(dt: Optional[datetime]) -> str:
    """Serialize a timestamp into compact UTC ISO-8601 format for JSON diagnostics."""
    if not dt:
        return ""
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
