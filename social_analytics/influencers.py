"""Influencer ranking and efficiency scoring."""
from __future__ import annotations
from .audience import author_profiles
from .utils import safe_div

def rank_influencers(posts, limit=10, min_followers=0):
    rows = []
    for profile in author_profiles(posts):
        if profile["followers"] < min_followers: continue
        efficiency = safe_div(profile["engagement"], profile["followers"])
        # score blends reach (log-ish via sqrt) with efficiency
        score = round((profile["followers"] ** 0.5) * (1 + efficiency * 10), 4)
        rows.append({**profile, "efficiency": round(efficiency,6), "score": score})
    return sorted(rows, key=lambda r: (-r["score"], r["handle"]))[:limit]

def most_efficient(posts, limit=10, min_followers=100):
    rows = [r for r in rank_influencers(posts, limit=10000, min_followers=min_followers)]
    return sorted(rows, key=lambda r: -r["efficiency"])[:limit]

def collaboration_shortlist(posts, budget_tiers=("nano","micro"), limit=10):
    return [r for r in rank_influencers(posts, limit=10000) if r["tier"] in budget_tiers][:limit]
