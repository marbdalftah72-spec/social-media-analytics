"""Dashboard assembly and Markdown / HTML / text reports."""
from __future__ import annotations
import html
from .metrics import totals, averages, by_platform, by_author, top_posts, overall_engagement_rate, engagement_mix
from .sentiment import sentiment_summary
from .topics import hashtag_frequency, keyword_frequency, mention_frequency
from .timeseries import daily_series, weekday_distribution, best_posting_hours, growth
from .anomalies import detect_anomalies, engagement_distribution
from .audience import reach_estimate, tier_breakdown
from .planner import posting_cadence, recommendations
from .utils import truncate

def build_dashboard(posts, brand="My Brand", top_n=10, anomaly_threshold=2.0):
    posts = list(posts)
    return {
        "brand": brand,
        "totals": totals(posts),
        "averages": averages(posts),
        "engagement_rate": round(overall_engagement_rate(posts), 6),
        "engagement_mix": engagement_mix(posts),
        "by_platform": by_platform(posts),
        "top_authors": by_author(posts, limit=top_n),
        "top_posts": [p.to_dict() for p in top_posts(posts, limit=top_n)],
        "sentiment": sentiment_summary(posts),
        "hashtags": hashtag_frequency(posts, limit=top_n),
        "keywords": keyword_frequency(posts, limit=top_n),
        "mentions": mention_frequency(posts, limit=top_n),
        "daily_series": daily_series(posts),
        "weekday_distribution": weekday_distribution(posts),
        "best_posting_hours": best_posting_hours(posts, limit=3),
        "growth_7d": growth(posts, days=7),
        "anomalies": detect_anomalies(posts, threshold=anomaly_threshold),
        "engagement_distribution": engagement_distribution(posts),
        "reach": reach_estimate(posts),
        "audience_tiers": tier_breakdown(posts),
        "cadence": posting_cadence(posts),
        "recommendations": recommendations(posts),
    }

def render_markdown(dashboard):
    t, s = dashboard["totals"], dashboard["sentiment"]
    lines = [f"# Social Media Analytics — {dashboard['brand']}", "",
             "## Overview", "",
             f"- Posts analysed: **{t['posts']}** across {t['platforms']} platform(s), {t['authors']} author(s)",
             f"- Total engagement: **{t['engagement']}** (likes {t['likes']}, shares {t['shares']}, comments {t['comments']})",
             f"- Total views: **{t['views']}**; engagement rate: **{dashboard['engagement_rate']:.2%}**",
             f"- Sentiment: positive {s['counts']['positive']}, neutral {s['counts']['neutral']}, negative {s['counts']['negative']} (net {s['net_sentiment']})",
             "", "## Platforms", "", "| Platform | Posts | Engagement | Rate |", "| --- | ---: | ---: | ---: |"]
    for name, row in dashboard["by_platform"].items():
        lines.append(f"| {name} | {row['posts']} | {row['engagement']} | {row['engagement_rate']:.2%} |")
    lines += ["", "## Top posts", ""]
    for post in dashboard["top_posts"][:5]:
        lines.append(f"- **@{post['author']}** ({post['platform']}, {post['engagement']} engagement): {truncate(post['text'], 100)}")
    lines += ["", "## Top hashtags", ""]
    lines += [f"- #{row['hashtag']} — {row['count']}" for row in dashboard["hashtags"][:10]] or ["- (none)"]
    lines += ["", "## Recommendations", ""]
    lines += [f"- {tip}" for tip in dashboard["recommendations"]]
    lines.append("")
    return "\n".join(lines)

def render_text(dashboard):
    t = dashboard["totals"]
    return (f"Social Media Analytics — {dashboard['brand']}\n"
            f"Posts: {t['posts']}  Engagement: {t['engagement']}  Views: {t['views']}\n"
            f"Engagement rate: {dashboard['engagement_rate']:.2%}  "
            f"Net sentiment: {dashboard['sentiment']['net_sentiment']}\n")

def render_html(dashboard):
    t = dashboard["totals"]
    rows = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{r['posts']}</td><td>{r['engagement']}</td></tr>"
        for name, r in dashboard["by_platform"].items())
    tips = "".join(f"<li>{html.escape(tip)}</li>" for tip in dashboard["recommendations"])
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<title>Social Media Analytics — {html.escape(dashboard['brand'])}</title></head><body>"
            f"<h1>Social Media Analytics — {html.escape(dashboard['brand'])}</h1>"
            f"<p>Posts: {t['posts']} · Engagement: {t['engagement']} · Views: {t['views']} · "
            f"Rate: {dashboard['engagement_rate']:.2%}</p>"
            f"<table><thead><tr><th>Platform</th><th>Posts</th><th>Engagement</th></tr></thead>"
            f"<tbody>{rows}</tbody></table><h2>Recommendations</h2><ul>{tips}</ul></body></html>\n")
