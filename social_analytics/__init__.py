"""Social Media Analytics — a dependency-free analytics toolkit.

Quick start:
    >>> from social_analytics import SocialAnalyticsAPI, sample_posts
    >>> api = SocialAnalyticsAPI()
    >>> api.store.add_many(sample_posts())
    >>> api.dashboard()["totals"]["posts"]
    12
"""
from .api import SocialAnalyticsAPI
from .config import Config
from .models import Post, Author, Campaign, PLATFORMS
from .store import PostStore
from .sample_data import sample_posts
from .validation import ValidationError, validate_post_dict

__version__ = "1.0.0"
__all__ = ["SocialAnalyticsAPI", "Config", "Post", "Author", "Campaign", "PLATFORMS",
           "PostStore", "sample_posts", "ValidationError", "validate_post_dict", "__version__"]
