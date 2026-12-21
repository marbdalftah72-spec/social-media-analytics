# API reference

## Direct Python API

```python
from social_analytics import SocialAnalyticsAPI, Config, PostStore, sample_posts

api = SocialAnalyticsAPI(config=Config(brand="Acme", top_n=10))
api.add_post({...})            # validate + store one post -> dict
api.ingest([ {...}, {...} ])   # batch -> {"added": n, "errors": [...]}
api.dashboard()                # full dashboard dict
api.report("markdown"|"html"|"text")
api.search(query="launch", platform="twitter", hashtag="analytics",
           min_engagement=100, sentiment="positive", sort="engagement")
api.campaign({"name": "Launch", "hashtags": ["launch"], "goal_engagement": 5000})
```

## HTTP-like routing

`api.handle_request(method, path, payload=None)` returns `(status, body)`
where `body` is JSON-serialisable. It is transport-agnostic: mount it
behind any web framework, or call it in-process (as the tests do).

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | status + stored post count |
| GET | `/dashboard` | full dashboard |
| GET | `/posts?page=1&per_page=20` | paginated posts |
| POST | `/posts` | add one post (201, or 400 with `error`) |
| POST | `/ingest` | `{"posts": [...]}` batch ingest |
| GET | `/posts/{id}` | one post (404 if absent) |
| DELETE | `/posts/{id}` | remove one post |
| GET | `/search?q=&platform=&hashtag=&limit=` | filtered search |
| GET | `/sentiment` | sentiment summary |
| GET | `/hashtags?limit=` | hashtag frequency |
| GET | `/competitors?brands=a,b` | share of voice (400 without `brands`) |
| GET | `/influencers?limit=` | ranked influencers |
| GET | `/anomalies` | engagement spikes/dips |
| GET | `/report?format=markdown\|html\|text` | rendered report |
| POST | `/campaigns/report` | campaign definition -> performance report |

Unknown routes return `404 {"error": ...}`; validation failures return
`400 {"error": ...}` with a human-readable message.
