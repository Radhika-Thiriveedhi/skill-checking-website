"""Unit tests for date formatting, parsing, window checks, and countdowns."""
from datetime import timedelta

from app.utils.date_helpers import (
    format_date,
    format_datetime,
    is_within_window,
    minutes_remaining,
    parse_date_input,
    time_ago,
    utc_now,
)


def test_date_helpers_formatting_and_windows():
    ref = utc_now()
    assert time_ago(ref) == "Just now"
    assert format_date(None) == "—"
    assert format_datetime(ref) != "—"
    assert parse_date_input("2026-12-09").day == 9
    assert parse_date_input("bad-date") is None
    assert is_within_window(ref - timedelta(days=2), 3, now=ref) is True
    assert is_within_window(ref - timedelta(days=5), 3, now=ref) is False
    assert is_within_window(None, 3, now=ref) is False
    assert minutes_remaining(ref + timedelta(minutes=15), now=ref) == 15
    assert minutes_remaining(ref - timedelta(minutes=2), now=ref) == 0
