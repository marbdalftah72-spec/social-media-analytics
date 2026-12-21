"""Ingest posts from JSON / CSV text or files."""
from __future__ import annotations
import csv, io, json
from pathlib import Path
from .validation import validate_batch

NUMERIC = ("likes", "shares", "comments", "views", "followers")

def _coerce(row):
    row = dict(row)
    for field in NUMERIC:
        if row.get(field) not in (None, ""):
            try: row[field] = int(float(row[field]))
            except (TypeError, ValueError): pass
    for field in ("hashtags", "mentions"):
        if isinstance(row.get(field), str):
            row[field] = [x.strip() for x in row[field].replace(";", ",").split(",") if x.strip()]
    return row

def parse_json(text):
    data = json.loads(text)
    rows = data.get("posts", []) if isinstance(data, dict) else data
    if not isinstance(rows, list): raise ValueError("JSON must be a list or {\"posts\": [...]}")
    return validate_batch([_coerce(r) for r in rows])

def parse_csv(text):
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None: raise ValueError("CSV header row is required")
    return validate_batch([_coerce(r) for r in reader])

def parse_file(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".csv": return parse_csv(text)
    if path.suffix.lower() in (".json", ".jsonl"):
        if path.suffix.lower() == ".jsonl":
            rows = [json.loads(line) for line in text.splitlines() if line.strip()]
            return validate_batch([_coerce(r) for r in rows])
        return parse_json(text)
    raise ValueError(f"unsupported file type: {path.suffix} (use .json, .jsonl or .csv)")
