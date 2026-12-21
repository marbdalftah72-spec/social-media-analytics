"""Time-based analysis: daily series, peaks, posting patterns."""
from __future__ import annotations
from collections import Counter, defaultdict
from datetime import timedelta
from .utils import mean, percent_change

def daily_series(posts):
    groups = defaultdict(list)
    for p in posts: groups[p.created_at.date().isoformat()].append(p)
    return [{"date": day, "posts": len(rows), "engagement": sum(p.engagement for p in rows),
             "views": sum(p.views for p in rows)} for day, rows in sorted(groups.items())]

def fill_missing_days(series):
    if not series: return []
    from datetime import date
    by_date = {row["date"]: row for row in series}
    start = date.fromisoformat(series[0]["date"]); end = date.fromisoformat(series[-1]["date"])
    out, current = [], start
    while current <= end:
        key = current.isoformat()
        out.append(by_date.get(key, {"date": key, "posts": 0, "engagement": 0, "views": 0}))
        current += timedelta(days=1)
    return out

def rolling_average(values, window=3):
    if window <= 0: raise ValueError("window must be positive")
    values = list(values)
    return [round(mean(values[max(0, i-window+1):i+1]), 4) for i in range(len(values))]

def peak_day(posts, metric="engagement"):
    series = daily_series(posts)
    return max(series, key=lambda r: r[metric]) if series else None

def weekday_distribution(posts):
    names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    counts = Counter(p.created_at.weekday() for p in posts)
    engagement = Counter()
    for p in posts: engagement[p.created_at.weekday()] += p.engagement
    return [{"weekday": names[i], "posts": counts.get(i,0), "engagement": engagement.get(i,0),
             "avg_engagement": round(engagement.get(i,0)/counts[i],4) if counts.get(i) else 0.0} for i in range(7)]

def hour_distribution(posts):
    counts, engagement = Counter(), Counter()
    for p in posts:
        counts[p.created_at.hour] += 1; engagement[p.created_at.hour] += p.engagement
    return [{"hour": h, "posts": counts.get(h,0), "engagement": engagement.get(h,0),
             "avg_engagement": round(engagement.get(h,0)/counts[h],4) if counts.get(h) else 0.0} for h in range(24)]

def best_posting_hours(posts, limit=3, min_posts=1):
    rows = [r for r in hour_distribution(posts) if r["posts"] >= min_posts]
    return sorted(rows, key=lambda r: (-r["avg_engagement"], r["hour"]))[:limit]

def growth(posts, days=7):
    """Compare engagement in the last `days` vs the preceding `days`."""
    posts = sorted(posts, key=lambda p: p.created_at)
    if not posts: return {"recent_engagement":0,"previous_engagement":0,"percent_change":0.0}
    cutoff = posts[-1].created_at - timedelta(days=days)
    prior_cutoff = cutoff - timedelta(days=days)
    recent = sum(p.engagement for p in posts if p.created_at > cutoff)
    previous = sum(p.engagement for p in posts if prior_cutoff < p.created_at <= cutoff)
    return {"recent_engagement": recent, "previous_engagement": previous,
            "percent_change": round(percent_change(previous, recent), 4)}
