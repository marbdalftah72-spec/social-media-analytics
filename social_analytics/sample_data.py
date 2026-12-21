"""Deterministic built-in sample dataset for demos and smoke tests."""
from __future__ import annotations
from .models import Post

_ROWS = [
    ("1","twitter","acme","We love launching our new analytics dashboard today! #analytics #launch", "2026-01-05T09:00:00Z", 420, 90, 35, 20000, 50000),
    ("2","instagram","acme","Beautiful behind the scenes from the team. Great energy! #team #analytics", "2026-01-05T13:00:00Z", 900, 40, 80, 30000, 80000),
    ("3","linkedin","acme","Excellent results: customers report amazing growth with better reporting. #analytics #growth", "2026-01-06T10:00:00Z", 300, 120, 45, 15000, 40000),
    ("4","twitter","rivalco","Our reporting is great too. Check the new charts #analytics", "2026-01-06T11:00:00Z", 150, 20, 10, 9000, 30000),
    ("5","twitter","fan_one","@acme this dashboard is awesome, best tool I have used, thank you!", "2026-01-07T09:30:00Z", 60, 5, 4, 2000, 1200),
    ("6","facebook","acme","Happy to share customer stories and success tips. #growth #community", "2026-01-07T18:00:00Z", 500, 70, 60, 25000, 60000),
    ("7","twitter","critic","The export is broken and frustrating, a poor experience", "2026-01-08T08:00:00Z", 20, 2, 15, 5000, 800),
    ("8","tiktok","acme","Watch the fantastic 30 second tour #launch #analytics", "2026-01-08T20:00:00Z", 5000, 800, 300, 200000, 150000),
    ("9","youtube","acme","Full walkthrough: excellent reporting for every team #analytics", "2026-01-09T16:00:00Z", 1200, 150, 90, 60000, 90000),
    ("10","twitter","acme","Thanks to our wonderful community for the feedback #community", "2026-01-10T09:00:00Z", 350, 45, 30, 18000, 50000),
    ("11","instagram","creator_lee","I recommend this, impressive charts and a perfect workflow #analytics", "2026-01-11T12:00:00Z", 2000, 100, 120, 80000, 250000),
    ("12","linkedin","rivalco","Announcing updates to our platform #growth", "2026-01-12T10:00:00Z", 100, 15, 8, 7000, 30000),
]

def sample_posts():
    return [Post(id=r[0], platform=r[1], author=r[2], text=r[3], created_at=r[4],
                 likes=r[5], shares=r[6], comments=r[7], views=r[8], followers=r[9]) for r in _ROWS]

def sample_dicts():
    return [p.to_dict() for p in sample_posts()]
