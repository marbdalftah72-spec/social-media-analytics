"""Audience and author analytics."""
from __future__ import annotations
from collections import defaultdict
from .models import Author
from .utils import mean, safe_div

def author_profiles(posts):
    groups = defaultdict(list)
    for p in posts: groups[(p.author, p.platform)].append(p)
    profiles = []
    for (handle, platform), rows in groups.items():
        author = Author(handle=handle, platform=platform, followers=max(p.followers for p in rows))
        profiles.append({**author.to_dict(), "posts": len(rows),
                         "engagement": sum(p.engagement for p in rows),
                         "avg_engagement_rate": round(mean([p.engagement_rate for p in rows]),6)})
    return sorted(profiles, key=lambda r: -r["followers"])

def tier_breakdown(posts):
    tiers = defaultdict(int)
    seen = {}
    for p in posts: seen[p.author.lower()] = max(seen.get(p.author.lower(),0), p.followers)
    for followers in seen.values():
        tiers[Author(handle="x", followers=followers).tier] += 1
    return dict(tiers)

def reach_estimate(posts):
    """Unique-author follower sum (upper bound) and total views."""
    seen = {}
    for p in posts: seen[p.author.lower()] = max(seen.get(p.author.lower(),0), p.followers)
    return {"potential_reach": sum(seen.values()), "total_views": sum(p.views for p in posts),
            "view_through_rate": round(safe_div(sum(p.views for p in posts), sum(seen.values())),4)}

def follower_growth(start, end, periods=1):
    if periods <= 0: raise ValueError("periods must be positive")
    return {"absolute": end-start, "percent": round(safe_div(end-start, start)*100,4),
            "per_period": round((end-start)/periods,4)}

def engagement_per_follower(posts):
    rows = []
    for profile in author_profiles(posts):
        rows.append({"author": profile["handle"],
                     "rate": round(safe_div(profile["engagement"], profile["followers"]),6)})
    return sorted(rows, key=lambda r: -r["rate"])
