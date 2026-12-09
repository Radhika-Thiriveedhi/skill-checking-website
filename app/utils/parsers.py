"""Defensive parsing and list pagination helpers."""


def safe_int(value, default: int = 0) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def safe_float(value, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def parse_tags(raw: str, max_items: int = 10) -> list[str]:
    seen = []
    for part in (raw or "").split(","):
        cleaned = " ".join(part.strip().split())
        if cleaned and cleaned.lower() not in {s.lower() for s in seen}:
            seen.append(cleaned)
        if len(seen) >= max_items:
            break
    return seen


def paginate_items(items: list, page: int = 1, per_page: int = 12) -> dict:
    per = max(1, int(per_page))
    total = len(items)
    total_pages = max(1, (total + per - 1) // per)
    cur = min(max(1, int(page)), total_pages)
    start = (cur - 1) * per
    return {
        "items": items[start : start + per],
        "page": cur,
        "per_page": per,
        "total": total,
        "total_pages": total_pages,
        "has_prev": cur > 1,
        "has_next": cur < total_pages,
    }
