"""Outlier / anomaly detection over engagement."""
from __future__ import annotations
from .utils import mean, stddev, median

def z_scores(values):
    values = list(values); m, sd = mean(values), stddev(values)
    return [0.0]*len(values) if sd == 0 else [(v-m)/sd for v in values]

def detect_anomalies(posts, threshold=2.0):
    posts = list(posts)
    scores = z_scores([p.engagement for p in posts])
    return [{"post_id": p.id, "author": p.author, "platform": p.platform,
             "engagement": p.engagement, "z_score": round(z,4),
             "direction": "spike" if z > 0 else "dip"}
            for p, z in zip(posts, scores) if abs(z) >= threshold]

def iqr_outliers(values):
    vals = sorted(values)
    if len(vals) < 4: return []
    def pct(q):
        idx = (len(vals)-1)*q; lo = int(idx); hi = min(lo+1, len(vals)-1)
        return vals[lo] + (vals[hi]-vals[lo])*(idx-lo)
    q1, q3 = pct(0.25), pct(0.75); iqr = q3-q1
    return [v for v in vals if v < q1-1.5*iqr or v > q3+1.5*iqr]

def engagement_distribution(posts):
    values = sorted(p.engagement for p in posts)
    if not values: return {"min":0,"max":0,"mean":0.0,"median":0.0,"stddev":0.0}
    return {"min": values[0], "max": values[-1], "mean": round(mean(values),4),
            "median": median(values), "stddev": round(stddev(values),4)}
