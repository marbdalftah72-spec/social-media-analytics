"""Runnable demo: python examples/demo.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from social_analytics import SocialAnalyticsAPI, sample_posts, Config

api = SocialAnalyticsAPI(config=Config(brand="Acme"))
api.store.add_many(sample_posts())
print(api.report("markdown"))
status, body = api.handle_request("GET", "/competitors?brands=acme,rivalco")
print("Share of voice:", body["share_of_voice"])
