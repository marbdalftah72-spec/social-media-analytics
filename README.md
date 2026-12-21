# Social Media Analytics

A dependency-free (Python standard library only) social media analytics
platform: ingest posts from JSON/CSV, then analyse engagement, sentiment,
hashtags, audience, campaigns, competitors and influencers — through a
Python API, an HTTP-like routing facade, or a command-line interface.

## Features

- **Ingestion & persistence** — JSON, JSONL and CSV parsing with per-row
  validation errors (one bad row never aborts a batch); in-memory store
  with JSON save/load.
- **Engagement metrics** — totals, averages, medians, engagement rate,
  per-platform and per-author breakdowns, top posts, virality score,
  engagement mix.
- **Sentiment** — transparent lexicon scoring with negation and
  intensifier handling; positive/neutral/negative shares and net sentiment.
- **Topics** — hashtag/mention/keyword frequency, hashtag co-occurrence
  and hashtag engagement.
- **Time series** — daily series with gap filling, rolling averages,
  peak day, weekday/hour distributions, best posting hours, 7-day growth.
- **Anomalies** — z-score spike/dip detection and IQR outliers.
- **Audience & influencers** — author profiles, follower tiers, reach
  estimates, efficiency scoring and collaboration shortlists.
- **Campaigns & competitors** — keyword/hashtag/platform/date matching,
  goal progress, share of voice with per-brand sentiment.
- **Planning** — posting cadence, data-driven recommendations, weekly plan.
- **Reporting & export** — Markdown, HTML and text reports; JSON/CSV export.
- **Search** — keyword, platform, author, hashtag, sentiment and
  engagement filters with sorting and pagination.

## Quick start

No installation or dependencies required (Python 3.9+):

```bash
python -m social_analytics demo
python -m social_analytics demo --format json
python -m social_analytics analyze examples/sample_posts.json
python -m social_analytics analyze posts.csv --format html --out report.html
python -m social_analytics search examples/sample_posts.json dashboard --platform twitter
python -m social_analytics stats examples/sample_posts.json
python -m social_analytics export examples/sample_posts.json posts.csv
python examples/demo.py
```

## Python API

```python
from social_analytics import SocialAnalyticsAPI, sample_posts, Config

api = SocialAnalyticsAPI(config=Config(brand="Acme"))
api.store.add_many(sample_posts())
dashboard = api.dashboard()
print(dashboard["totals"], dashboard["sentiment"])
print(api.report("markdown"))

# HTTP-like routing (no server required)
status, body = api.handle_request("GET", "/competitors?brands=acme,rivalco")
status, body = api.handle_request("POST", "/posts", {
    "id": "99", "platform": "twitter", "author": "acme",
    "text": "Great news #launch", "created_at": "2026-01-13T09:00:00Z",
    "likes": 120, "views": 4000})
```

## Input format

A JSON list (or `{"posts": [...]}`), JSONL, or CSV with columns:

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | unique per dataset |
| `platform` | yes | twitter, instagram, facebook, linkedin, tiktok, youtube, threads, mastodon, other |
| `author` | yes | handle, with or without `@` |
| `text` | yes | hashtags/mentions are extracted automatically |
| `created_at` | yes | ISO-8601, e.g. `2026-01-05T09:00:00Z` |
| `likes`, `shares`, `comments`, `views`, `followers` | no | non-negative integers |
| `hashtags`, `mentions`, `url` | no | merged with values extracted from `text` |

## Project layout

```
social_analytics/   24 modules: models, validation, store, ingest, metrics,
                    sentiment, topics, timeseries, anomalies, audience,
                    campaigns, competitors, influencers, planner, search,
                    export, reporting, api, cli, config, utils, sample_data
tests/              unittest suite (50+ tests)
docs/               architecture, API, CLI and metrics guides
examples/           sample dataset + runnable demo
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [CLI guide](docs/cli.md)
- [Metrics definitions](docs/metrics.md)

## Author

Ammar, AI Engineer.

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Social Media Analytics cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Social%20Media%20Analytics&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Social Media Analytics repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=social-media-analytics&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
