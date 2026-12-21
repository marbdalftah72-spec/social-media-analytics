"""Content planning: cadence, best slots, recommendations."""
from __future__ import annotations
from collections import Counter
from .timeseries import best_posting_hours, weekday_distribution
from .topics import hashtag_engagement
from .metrics import engagement_mix

def posting_cadence(posts):
    if not posts: return {"posts":0,"active_days":0,"posts_per_active_day":0.0}
    days = {p.created_at.date() for p in posts}
    span = (max(days)-min(days)).days + 1
    return {"posts": len(posts), "active_days": len(days), "span_days": span,
            "posts_per_active_day": round(len(posts)/len(days),4),
            "posts_per_calendar_day": round(len(posts)/span,4)}

def recommendations(posts):
    posts = list(posts); tips = []
    if not posts: return ["Ingest some posts before requesting recommendations."]
    hours = best_posting_hours(posts, limit=1)
    if hours: tips.append(f"Best posting hour (UTC) is {hours[0]['hour']:02d}:00 based on average engagement.")
    weekdays = sorted(weekday_distribution(posts), key=lambda r:-r["avg_engagement"])
    if weekdays and weekdays[0]["posts"]:
        tips.append(f"Strongest weekday is {weekdays[0]['weekday']}.")
    tags = hashtag_engagement(posts, limit=1)
    if tags: tips.append(f"Top hashtag by average engagement: #{tags[0]['hashtag']}.")
    mix = engagement_mix(posts)
    weakest = min(mix, key=mix.get)
    tips.append(f"Weakest engagement component is {weakest} ({mix[weakest]:.1%} of engagement); design content to lift it.")
    platforms = Counter(p.platform for p in posts)
    if len(platforms) == 1:
        tips.append("All posts are on one platform; consider cross-posting to diversify reach.")
    cadence = posting_cadence(posts)
    if cadence["posts_per_calendar_day"] < 0.5:
        tips.append("Posting cadence is below one post every two days; increase frequency for steadier reach.")
    return tips

def weekly_plan(posts, posts_per_week=7):
    if posts_per_week <= 0: raise ValueError("posts_per_week must be positive")
    hours = best_posting_hours(posts, limit=3) or [{"hour":9},{"hour":13},{"hour":18}]
    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    return [{"day": days[i % 7], "hour_utc": hours[i % len(hours)]["hour"], "slot": i+1}
            for i in range(posts_per_week)]
