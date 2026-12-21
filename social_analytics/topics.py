"""Hashtags, mentions, keywords and topic extraction."""
from __future__ import annotations
import re
from collections import Counter
from itertools import combinations
from .sentiment import tokenize

STOPWORDS = {"the","a","an","and","or","to","of","in","on","for","with","is","are","was","were","be","this","that","it","as","at","by","from","we","you","i","our","your","my","have","has","will","can","just","about","into","over","after","before","today","new"}

def hashtag_frequency(posts, limit=20):
    counter = Counter(tag for p in posts for tag in p.hashtags)
    return [{"hashtag": tag, "count": n} for tag, n in counter.most_common(limit)]

def mention_frequency(posts, limit=20):
    counter = Counter(m for p in posts for m in p.mentions)
    return [{"mention": m, "count": n} for m, n in counter.most_common(limit)]

def keyword_frequency(posts, limit=20):
    counter = Counter()
    for p in posts:
        for token in tokenize(p.text):
            if token not in STOPWORDS and len(token) > 2:
                counter[token] += 1
    return [{"keyword": k, "count": n} for k, n in counter.most_common(limit)]

def hashtag_cooccurrence(posts, limit=20):
    counter = Counter()
    for p in posts:
        for pair in combinations(sorted(set(p.hashtags)), 2):
            counter[pair] += 1
    return [{"pair": list(pair), "count": n} for pair, n in counter.most_common(limit)]

def hashtag_engagement(posts, limit=20):
    totals, counts = Counter(), Counter()
    for p in posts:
        for tag in p.hashtags:
            totals[tag] += p.engagement; counts[tag] += 1
    rows = [{"hashtag": t, "posts": counts[t], "engagement": totals[t],
             "avg_engagement": round(totals[t]/counts[t], 4)} for t in counts]
    return sorted(rows, key=lambda r: (-r["avg_engagement"], r["hashtag"]))[:limit]

def extract_urls(text):
    return re.findall(r"https?://[^\s)]+", str(text))

def posts_with_links(posts):
    return [p for p in posts if extract_urls(p.text) or p.url]
