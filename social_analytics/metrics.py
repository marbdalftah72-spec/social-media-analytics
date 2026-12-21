"""Engagement metrics and breakdowns."""
from __future__ import annotations
from collections import Counter, defaultdict
from .utils import mean, median, safe_div

def totals(posts):
    posts = list(posts)
    return {
        "posts": len(posts),
        "likes": sum(p.likes for p in posts),
        "shares": sum(p.shares for p in posts),
        "comments": sum(p.comments for p in posts),
        "views": sum(p.views for p in posts),
        "engagement": sum(p.engagement for p in posts),
        "authors": len({p.author.lower() for p in posts}),
        "platforms": len({p.platform for p in posts}),
    }

def averages(posts):
    posts = list(posts)
    return {
        "avg_likes": round(mean([p.likes for p in posts]), 4),
        "avg_shares": round(mean([p.shares for p in posts]), 4),
        "avg_comments": round(mean([p.comments for p in posts]), 4),
        "avg_views": round(mean([p.views for p in posts]), 4),
        "avg_engagement": round(mean([p.engagement for p in posts]), 4),
        "median_engagement": median([p.engagement for p in posts]),
        "avg_engagement_rate": round(mean([p.engagement_rate for p in posts]), 6),
    }

def overall_engagement_rate(posts):
    posts = list(posts)
    return safe_div(sum(p.engagement for p in posts), sum(p.views or p.followers for p in posts))

def by_platform(posts):
    groups = defaultdict(list)
    for p in posts: groups[p.platform].append(p)
    result = {}
    for platform, rows in sorted(groups.items()):
        t = totals(rows)
        t["share_of_posts"] = round(safe_div(len(rows), sum(len(v) for v in groups.values())), 4)
        t["avg_engagement"] = round(mean([p.engagement for p in rows]), 4)
        t["engagement_rate"] = round(overall_engagement_rate(rows), 6)
        result[platform] = t
    return result

def by_author(posts, limit=10):
    groups = defaultdict(list)
    for p in posts: groups[p.author].append(p)
    rows = []
    for author, items in groups.items():
        rows.append({"author": author, "posts": len(items),
                     "engagement": sum(p.engagement for p in items),
                     "views": sum(p.views for p in items),
                     "followers": max((p.followers for p in items), default=0),
                     "avg_engagement": round(mean([p.engagement for p in items]), 4),
                     "platforms": sorted({p.platform for p in items})})
    return sorted(rows, key=lambda r: (-r["engagement"], r["author"]))[:limit]

def top_posts(posts, limit=10, key="engagement"):
    keys = {"engagement": lambda p: p.engagement, "likes": lambda p: p.likes,
            "shares": lambda p: p.shares, "comments": lambda p: p.comments,
            "views": lambda p: p.views, "rate": lambda p: p.engagement_rate}
    if key not in keys: raise ValueError(f"unknown ranking key: {key}")
    return sorted(posts, key=lambda p: (-keys[key](p), p.id))[:limit]

def virality_score(post):
    """0-100 heuristic: share-weighted engagement relative to reach."""
    if not post.views and not post.followers: return 0.0
    weighted = post.likes + post.comments * 2 + post.shares * 3
    return round(min(100.0, weighted / (post.views or post.followers) * 100), 4)

def engagement_mix(posts):
    t = totals(posts); total = t["engagement"] or 1
    return {k: round(t[k] / total, 4) for k in ("likes", "shares", "comments")}

def platform_counts(posts):
    return dict(Counter(p.platform for p in posts).most_common())
