"""Unit tests for primitive parsers, tag normalization, and pagination."""
from app.utils.parsers import paginate_items, parse_tags, safe_float, safe_int


def test_parsers_and_tag_dedup():
    assert safe_int(" 15 ") == 15
    assert safe_int("invalid", -1) == -1
    assert safe_float("88.5") == 88.5
    assert safe_float(None, 2.0) == 2.0
    assert parse_tags("Python, flask, python , SQL ") == ["Python", "flask", "SQL"]


def test_paginate_items_bounds():
    page1 = paginate_items(list(range(15)), page=1, per_page=6)
    assert page1["items"] == [0, 1, 2, 3, 4, 5] and page1["total_pages"] == 3 and page1["has_next"] is True
    last = paginate_items(list(range(15)), page=99, per_page=6)
    assert last["page"] == 3 and last["items"] == [12, 13, 14] and last["has_next"] is False
