"""Export posts / summaries to JSON, CSV and Markdown tables."""
from __future__ import annotations
import csv, io, json
from pathlib import Path

FIELDS = ["id","platform","author","text","created_at","likes","shares","comments","views","followers","engagement","engagement_rate"]

def posts_to_json(posts, indent=2):
    return json.dumps([p.to_dict() for p in posts], indent=indent, ensure_ascii=False)

def posts_to_csv(posts):
    buffer = io.StringIO(); writer = csv.DictWriter(buffer, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    for p in posts: writer.writerow(p.to_dict())
    return buffer.getvalue()

def summary_to_markdown_table(summary):
    lines = ["| Metric | Value |", "| --- | --- |"]
    for key, value in summary.items():
        if not isinstance(value, (dict, list)):
            lines.append(f"| {key} | {value} |")
    return "\n".join(lines) + "\n"

def write_export(posts, path):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".csv": path.write_text(posts_to_csv(posts), encoding="utf-8")
    elif path.suffix.lower() == ".json": path.write_text(posts_to_json(posts), encoding="utf-8")
    else: raise ValueError("export path must end in .csv or .json")
    return path
