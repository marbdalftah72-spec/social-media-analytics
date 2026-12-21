"""API-like facade: use programmatically or via handle_request routing.

Routes (method, path):
  GET  /health            GET  /dashboard       GET  /posts
  POST /posts             GET  /posts/{id}      DELETE /posts/{id}
  GET  /search?q=...      GET  /sentiment       GET  /hashtags
  GET  /report?format=md  POST /ingest          GET  /competitors?brands=a,b
  GET  /influencers       GET  /anomalies
"""
from __future__ import annotations
from urllib.parse import urlparse, parse_qs
from .config import Config
from .store import PostStore
from .validation import validate_post_dict, validate_batch, ValidationError
from .reporting import build_dashboard, render_markdown, render_html, render_text
from .search import search_posts, paginate
from .sentiment import sentiment_summary
from .topics import hashtag_frequency
from .competitors import share_of_voice
from .influencers import rank_influencers
from .anomalies import detect_anomalies
from .campaigns import campaign_report
from .models import Campaign

class SocialAnalyticsAPI:
    def __init__(self, store=None, config=None):
        self.store = store or PostStore()
        self.config = config or Config()

    # -- direct methods -------------------------------------------------
    def add_post(self, payload):
        post = validate_post_dict(payload); self.store.add(post); return post.to_dict()

    def ingest(self, rows):
        valid, errors = validate_batch(rows)
        result = self.store.add_many(valid)
        return {"added": result["added"], "errors": errors + [{"error": e} for e in result["errors"]]}

    def dashboard(self):
        return build_dashboard(self.store.all(), brand=self.config.brand,
                               top_n=self.config.top_n,
                               anomaly_threshold=self.config.anomaly_z_threshold)

    def report(self, fmt="markdown"):
        dash = self.dashboard()
        if fmt in ("markdown", "md"): return render_markdown(dash)
        if fmt == "html": return render_html(dash)
        if fmt == "text": return render_text(dash)
        raise ValidationError(f"unknown report format: {fmt}")

    def search(self, **kwargs):
        return [p.to_dict() for p in search_posts(self.store.all(), **kwargs)]

    def campaign(self, payload):
        return campaign_report(Campaign(**payload), self.store.all())

    # -- HTTP-like routing ----------------------------------------------
    def handle_request(self, method, path, payload=None):
        method = method.upper(); parsed = urlparse(path)
        route = parsed.path.rstrip("/") or "/"
        query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        try:
            if method == "GET" and route == "/health":
                return 200, {"status": "ok", "posts": len(self.store)}
            if method == "GET" and route == "/dashboard":
                return 200, self.dashboard()
            if method == "GET" and route == "/posts":
                page = paginate([p.to_dict() for p in self.store.all()],
                                page=int(query.get("page", 1)), per_page=int(query.get("per_page", 20)))
                return 200, page
            if method == "POST" and route == "/posts":
                return 201, self.add_post(payload or {})
            if method == "POST" and route == "/ingest":
                rows = (payload or {}).get("posts", payload if isinstance(payload, list) else [])
                return 200, self.ingest(rows)
            if route.startswith("/posts/"):
                post_id = route.split("/", 2)[2]
                if method == "GET":
                    post = self.store.get(post_id)
                    return (200, post.to_dict()) if post else (404, {"error": "post not found"})
                if method == "DELETE":
                    return (200, {"deleted": True}) if self.store.remove(post_id) else (404, {"error": "post not found"})
            if method == "GET" and route == "/search":
                return 200, {"results": self.search(query=query.get("q", ""),
                              platform=query.get("platform"), hashtag=query.get("hashtag"),
                              limit=int(query.get("limit", 50)))}
            if method == "GET" and route == "/sentiment":
                return 200, sentiment_summary(self.store.all())
            if method == "GET" and route == "/hashtags":
                return 200, {"hashtags": hashtag_frequency(self.store.all(), limit=int(query.get("limit", 20)))}
            if method == "GET" and route == "/competitors":
                brands = [b for b in query.get("brands", "").split(",") if b]
                if not brands: return 400, {"error": "brands query parameter is required"}
                return 200, {"share_of_voice": share_of_voice(self.store.all(), brands)}
            if method == "GET" and route == "/influencers":
                return 200, {"influencers": rank_influencers(self.store.all(), limit=int(query.get("limit", 10)))}
            if method == "GET" and route == "/anomalies":
                return 200, {"anomalies": detect_anomalies(self.store.all(), self.config.anomaly_z_threshold)}
            if method == "GET" and route == "/report":
                return 200, {"format": query.get("format", "markdown"), "content": self.report(query.get("format", "markdown"))}
            if method == "POST" and route == "/campaigns/report":
                return 200, self.campaign(payload or {})
            return 404, {"error": f"no route for {method} {route}"}
        except ValidationError as exc:
            return 400, {"error": str(exc)}
        except (TypeError, ValueError) as exc:
            return 400, {"error": str(exc)}
