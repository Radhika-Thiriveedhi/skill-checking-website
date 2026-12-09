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
