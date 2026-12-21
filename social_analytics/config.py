"""Runtime configuration."""
from __future__ import annotations
from dataclasses import dataclass
import os

@dataclass
class Config:
    brand: str = "My Brand"
    anomaly_z_threshold: float = 2.0
    sentiment_positive_threshold: float = 0.15
    sentiment_negative_threshold: float = -0.15
    top_n: int = 10
    timezone_name: str = "UTC"

    def __post_init__(self):
        if self.anomaly_z_threshold <= 0: raise ValueError("anomaly_z_threshold must be positive")
        if self.top_n <= 0: raise ValueError("top_n must be positive")
        if self.sentiment_negative_threshold >= self.sentiment_positive_threshold:
            raise ValueError("sentiment thresholds are inverted")

    @classmethod
    def from_env(cls, prefix="SOCIAL_ANALYTICS_"):
        values = {}
        if os.getenv(prefix + "BRAND"): values["brand"] = os.environ[prefix + "BRAND"]
        if os.getenv(prefix + "TOP_N"): values["top_n"] = int(os.environ[prefix + "TOP_N"])
        return cls(**values)

    def to_dict(self):
        return vars(self).copy()
