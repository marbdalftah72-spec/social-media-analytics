"""Full-text-ish search and filtering over posts."""
from __future__ import annotations
from .sentiment import analyze_text

def search_posts(posts, query="", platform=None, author=None, hashtag=None,
                 min_engagement=None, sentiment=None, limit=50, sort="recent"):
    rows = list(posts)
    if query:
        terms = query.lower().split()
        rows = [p for p in rows if all(t in p.text.lower() or t.lstrip("#") in p.hashtags for t in terms)]
    if platform: rows = [p for p in rows if p.platform == platform.lower()]
    if author: rows = [p for p in rows if p.author.lower() == author.lstrip("@").lower()]
    if hashtag: rows = [p for p in rows if hashtag.lstrip("#").lower() in p.hashtags]
    if min_engagement is not None: rows = [p for p in rows if p.engagement >= min_engagement]
    if sentiment: rows = [p for p in rows if analyze_text(p.text)["label"] == sentiment]
    sorters = {"recent": lambda p: p.created_at, "engagement": lambda p: p.engagement,
               "likes": lambda p: p.likes, "views": lambda p: p.views}
    if sort not in sorters: raise ValueError(f"unknown sort: {sort}")
    return sorted(rows, key=sorters[sort], reverse=True)[:limit]

def paginate(items, page=1, per_page=20):
    if page < 1 or per_page < 1: raise ValueError("page and per_page must be >= 1")
    items = list(items); start = (page-1)*per_page
    return {"page": page, "per_page": per_page, "total": len(items),
            "pages": (len(items)+per_page-1)//per_page if items else 0,
            "items": items[start:start+per_page]}
