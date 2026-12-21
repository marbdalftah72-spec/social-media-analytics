"""Brand / competitor share-of-voice analysis."""
from __future__ import annotations
from .sentiment import sentiment_summary
from .utils import safe_div

def brand_mentions(posts, brands):
    result = {}
    for brand in brands:
        key = str(brand).lower().lstrip("@#")
        result[brand] = [p for p in posts if key in p.text.lower()
                         or key in p.hashtags or key in p.mentions or p.author.lower() == key]
    return result

def share_of_voice(posts, brands):
    mentions = brand_mentions(posts, brands)
    total = sum(len(v) for v in mentions.values()) or 1
    rows = []
    for brand, items in mentions.items():
        rows.append({"brand": brand, "mentions": len(items),
                     "share": round(len(items)/total,4),
                     "engagement": sum(p.engagement for p in items),
                     "sentiment": sentiment_summary(items),
                     "platforms": sorted({p.platform for p in items})})
    return sorted(rows, key=lambda r: (-r["mentions"], str(r["brand"])))

def leader(posts, brands):
    rows = share_of_voice(posts, brands)
    return rows[0] if rows and rows[0]["mentions"] else None
