"""Shared utilities: dates, numbers, text normalisation."""
from __future__ import annotations
import re
from datetime import datetime, timezone

def parse_datetime(value):
    """Parse ISO-8601 string / datetime into aware datetime (UTC default)."""
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str) and value.strip():
        text = value.strip().replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(text)
        except ValueError as exc:
            raise ValueError(f"invalid datetime: {value!r}") from exc
    else:
        raise ValueError(f"invalid datetime: {value!r}")
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)

def format_datetime(dt):
    return parse_datetime(dt).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def safe_div(numerator, denominator, default=0.0):
    return numerator / denominator if denominator else default

def percent_change(old, new):
    if old == 0:
        return 0.0 if new == 0 else 100.0
    return (new - old) / abs(old) * 100.0

def clamp(value, low, high):
    if low > high:
        raise ValueError("low must be <= high")
    return max(low, min(high, value))

def normalize_text(text):
    return re.sub(r"\s+", " ", str(text or "")).strip()

def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return slug or "item"

def mean(values):
    vals = list(values)
    return sum(vals) / len(vals) if vals else 0.0

def median(values):
    vals = sorted(values)
    if not vals:
        return 0.0
    mid = len(vals) // 2
    return float(vals[mid]) if len(vals) % 2 else (vals[mid-1] + vals[mid]) / 2

def stddev(values):
    vals = list(values)
    if len(vals) < 2:
        return 0.0
    m = mean(vals)
    return (sum((v - m) ** 2 for v in vals) / len(vals)) ** 0.5

def chunked(items, size):
    if size <= 0:
        raise ValueError("size must be positive")
    items = list(items)
    return [items[i:i+size] for i in range(0, len(items), size)]

def truncate(text, limit=120):
    text = normalize_text(text)
    return text if len(text) <= limit else text[: max(0, limit-1)].rstrip() + "…"
