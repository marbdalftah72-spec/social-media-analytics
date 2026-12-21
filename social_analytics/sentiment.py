"""Transparent lexicon sentiment analysis (no external models)."""
from __future__ import annotations
import re
from collections import Counter

POSITIVE = {"love","great","excellent","amazing","awesome","happy","best","fantastic","wonderful","brilliant","enjoy","beautiful","perfect","good","win","success","thanks","thank","excited","glad","superb","outstanding","impressive","delight","favorite","recommend"}
NEGATIVE = {"hate","terrible","awful","bad","worst","horrible","sad","angry","fail","failure","broken","boring","poor","disappointing","disappointed","ugly","stupid","annoying","problem","issue","wrong","sucks","dreadful","pathetic","frustrating"}
NEGATORS = {"not","no","never","n't","dont","don't","cannot","can't"}
INTENSIFIERS = {"very","really","extremely","so","super","absolutely"}

def tokenize(text):
    return re.findall(r"[a-z']+", str(text).lower())

def analyze_text(text):
    tokens = tokenize(text)
    score, hits = 0.0, []
    for i, token in enumerate(tokens):
        weight = 0.0
        if token in POSITIVE: weight = 1.0
        elif token in NEGATIVE: weight = -1.0
        if weight:
            if i and tokens[i-1] in INTENSIFIERS: weight *= 1.5
            if any(t in NEGATORS for t in tokens[max(0, i-2):i]): weight = -weight
            score += weight; hits.append(token)
    normalized = score / max(1, len(hits)) if hits else 0.0
    # squash into [-1, 1] while preserving sign/order
    normalized = max(-1.0, min(1.0, normalized))
    label = "positive" if normalized > 0.15 else "negative" if normalized < -0.15 else "neutral"
    return {"score": round(normalized, 4), "raw_score": score, "label": label, "matched_words": hits}

def analyze_post(post):
    result = analyze_text(post.text); result["post_id"] = post.id; return result

def sentiment_summary(posts):
    results = [analyze_post(p) for p in posts]
    counts = Counter(r["label"] for r in results)
    total = len(results) or 1
    return {
        "counts": {k: counts.get(k, 0) for k in ("positive", "neutral", "negative")},
        "shares": {k: round(counts.get(k, 0) / total, 4) for k in ("positive", "neutral", "negative")},
        "average_score": round(sum(r["score"] for r in results) / total, 4) if results else 0.0,
        "net_sentiment": round((counts.get("positive",0)-counts.get("negative",0)) / total, 4) if results else 0.0,
    }

def most_positive(posts, limit=5):
    return sorted(posts, key=lambda p: -analyze_text(p.text)["score"])[:limit]

def most_negative(posts, limit=5):
    return sorted(posts, key=lambda p: analyze_text(p.text)["score"])[:limit]
