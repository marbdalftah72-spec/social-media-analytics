"""Core domain models."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
import re
from .utils import parse_datetime, format_datetime, normalize_text

PLATFORMS = ("twitter", "instagram", "facebook", "linkedin", "tiktok", "youtube", "threads", "mastodon", "other")

@dataclass
class Post:
    id: str
    platform: str
    author: str
    text: str
    created_at: object
    likes: int = 0
    shares: int = 0
    comments: int = 0
    views: int = 0
    followers: int = 0
    hashtags: list = field(default_factory=list)
    mentions: list = field(default_factory=list)
    url: str = ""

    def __post_init__(self):
        self.id = str(self.id).strip()
        self.platform = str(self.platform).strip().lower()
        self.author = str(self.author).strip().lstrip("@")
        self.text = normalize_text(self.text)
        self.created_at = parse_datetime(self.created_at)
        for name in ("likes", "shares", "comments", "views", "followers"):
            setattr(self, name, int(getattr(self, name) or 0))
        extracted_tags = [t.lower() for t in re.findall(r"#(\w+)", self.text)]
        self.hashtags = sorted({str(t).lower().lstrip("#") for t in (self.hashtags or [])} | set(extracted_tags))
        extracted_mentions = [m.lower() for m in re.findall(r"@(\w+)", self.text)]
        self.mentions = sorted({str(m).lower().lstrip("@") for m in (self.mentions or [])} | set(extracted_mentions))

    @property
    def engagement(self):
        return self.likes + self.shares + self.comments

    @property
    def engagement_rate(self):
        base = self.views or self.followers
        return self.engagement / base if base else 0.0

    def to_dict(self):
        data = asdict(self)
        data["created_at"] = format_datetime(self.created_at)
        data["engagement"] = self.engagement
        data["engagement_rate"] = round(self.engagement_rate, 6)
        return data

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("post must be a mapping")
        allowed = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in allowed})

@dataclass
class Author:
    handle: str
    platform: str = "other"
    followers: int = 0
    following: int = 0
    display_name: str = ""
    verified: bool = False

    def __post_init__(self):
        self.handle = str(self.handle).strip().lstrip("@")
        self.platform = str(self.platform).strip().lower()
        self.followers = int(self.followers or 0)
        self.following = int(self.following or 0)

    @property
    def follower_ratio(self):
        return self.followers / self.following if self.following else float(self.followers)

    @property
    def tier(self):
        if self.followers >= 1_000_000: return "mega"
        if self.followers >= 100_000: return "macro"
        if self.followers >= 10_000: return "micro"
        if self.followers >= 1_000: return "nano"
        return "emerging"

    def to_dict(self):
        data = asdict(self); data["tier"] = self.tier; data["follower_ratio"] = round(self.follower_ratio, 4); return data

@dataclass
class Campaign:
    name: str
    keywords: list = field(default_factory=list)
    hashtags: list = field(default_factory=list)
    platforms: list = field(default_factory=list)
    starts_at: object = None
    ends_at: object = None
    goal_engagement: int = 0

    def __post_init__(self):
        self.name = normalize_text(self.name)
        self.keywords = [str(k).lower() for k in self.keywords]
        self.hashtags = [str(h).lower().lstrip("#") for h in self.hashtags]
        self.platforms = [str(p).lower() for p in self.platforms]
        if self.starts_at: self.starts_at = parse_datetime(self.starts_at)
        if self.ends_at: self.ends_at = parse_datetime(self.ends_at)
        self.goal_engagement = int(self.goal_engagement or 0)

    def matches(self, post):
        if self.platforms and post.platform not in self.platforms: return False
        if self.starts_at and post.created_at < self.starts_at: return False
        if self.ends_at and post.created_at > self.ends_at: return False
        if not self.keywords and not self.hashtags: return True
        text = post.text.lower()
        return any(k in text for k in self.keywords) or any(h in post.hashtags for h in self.hashtags)

    def to_dict(self):
        data = asdict(self)
        for k in ("starts_at", "ends_at"):
            data[k] = format_datetime(data[k]) if data[k] else None
        return data
