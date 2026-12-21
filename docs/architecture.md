# Architecture

## Layers

1. **Domain** — `models.py` (`Post`, `Author`, `Campaign`), `utils.py`,
   `config.py`. Posts normalise platform/author, extract hashtags and
   mentions, and expose `engagement` / `engagement_rate`.
2. **Validation & ingestion** — `validation.py` enforces required fields,
   supported platforms, non-negative metrics and URL shape;
   `ingest.py` parses JSON/JSONL/CSV and collects per-row errors.
3. **Storage** — `store.py`: `PostStore`, an in-memory index by post id
   with filtering and JSON persistence (`save`/`load`).
4. **Analysis subsystems** — each is a pure-function module over a list of
   posts, independently testable:
   `metrics`, `sentiment`, `topics`, `timeseries`, `anomalies`,
   `audience`, `campaigns`, `competitors`, `influencers`, `planner`,
   `search`.
5. **Presentation** — `reporting.py` assembles one dashboard dict and
   renders Markdown/HTML/text; `export.py` writes JSON/CSV.
6. **Interfaces** — `api.py` (`SocialAnalyticsAPI` with direct methods and
   `handle_request(method, path, payload)` routing returning
   `(status, body)`) and `cli.py` (argparse subcommands). Both sit on the
   same core, so behaviour cannot drift between them.

## Design choices

- **Standard library only.** No third-party packages; runs anywhere
  Python 3.9+ runs.
- **Pure analysis functions.** Subsystems take `list[Post]` and return
  plain dicts/lists, so results serialise directly to JSON.
- **Fail-soft ingestion.** `validate_batch` returns valid posts plus a
  list of `{index, error}` records instead of raising on the first bad row.
- **Transparent sentiment.** A documented lexicon with negation and
  intensifier rules rather than an opaque model; see `docs/metrics.md`.
- **Deterministic sample data.** `sample_data.py` powers the demo and
  smoke tests with fixed, reviewable numbers.
