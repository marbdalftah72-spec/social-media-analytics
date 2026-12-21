# CLI guide

Run from the project root. `--brand` (before the subcommand) sets the
brand name used in reports.

```bash
python -m social_analytics --brand Acme demo
python -m social_analytics demo --format json
python -m social_analytics analyze posts.json
python -m social_analytics analyze posts.csv --format html --out report.html
python -m social_analytics analyze posts.json --format markdown --out report.md
python -m social_analytics search posts.json dashboard --platform twitter --limit 5
python -m social_analytics search posts.json --hashtag analytics
python -m social_analytics stats posts.json
python -m social_analytics stats            # built-in sample data
python -m social_analytics export posts.json posts.csv
```

## Subcommands

- `demo [--format markdown|html|text|json]` — analyse the built-in
  12-post sample dataset.
- `analyze FILE [--format ...] [--out PATH]` — analyse a JSON/JSONL/CSV
  file. Invalid rows are reported as warnings on stderr and skipped.
- `search FILE [QUERY] [--platform P] [--hashtag H] [--limit N]` —
  print matching posts as JSON.
- `stats [FILE]` — headline totals, engagement rate and sentiment as JSON.
- `export FILE OUT.csv|OUT.json` — convert/normalise a dataset.

Exit codes: `0` on success, `2` on file or validation errors.
