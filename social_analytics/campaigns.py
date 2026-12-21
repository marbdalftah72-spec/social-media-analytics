"""Campaign matching and performance."""
from __future__ import annotations
from .metrics import totals, averages, overall_engagement_rate
from .sentiment import sentiment_summary
from .utils import safe_div

def campaign_posts(campaign, posts):
    return [p for p in posts if campaign.matches(p)]

def campaign_report(campaign, posts):
    rows = campaign_posts(campaign, posts)
    engagement = sum(p.engagement for p in rows)
    return {"campaign": campaign.to_dict(), "matched_posts": len(rows),
            "totals": totals(rows), "averages": averages(rows),
            "engagement_rate": round(overall_engagement_rate(rows),6),
            "sentiment": sentiment_summary(rows),
            "goal_engagement": campaign.goal_engagement,
            "goal_progress": round(safe_div(engagement, campaign.goal_engagement),4) if campaign.goal_engagement else None,
            "top_post_ids": [p.id for p in sorted(rows, key=lambda p:-p.engagement)[:5]]}

def compare_campaigns(campaigns, posts):
    reports = [campaign_report(c, posts) for c in campaigns]
    return sorted(reports, key=lambda r: -r["totals"]["engagement"])

def unattributed_posts(campaigns, posts):
    return [p for p in posts if not any(c.matches(p) for c in campaigns)]
