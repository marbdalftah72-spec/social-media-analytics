import unittest
from social_analytics.models import Post, Author, Campaign
from social_analytics.validation import validate_post_dict, validate_batch, validate_limit, ValidationError
from social_analytics.utils import parse_datetime, percent_change, slugify, clamp, chunked, median

def make(**kw):
    base = dict(id="1", platform="Twitter", author="@acme", text="Hello #Launch @Team",
                created_at="2026-01-05T09:00:00Z", likes=10, shares=2, comments=3, views=100, followers=1000)
    base.update(kw); return Post(**base)

class TestModels(unittest.TestCase):
    def test_platform_normalised(self): self.assertEqual(make().platform, "twitter")
    def test_author_at_stripped(self): self.assertEqual(make().author, "acme")
    def test_hashtag_extracted(self): self.assertIn("launch", make().hashtags)
    def test_mention_extracted(self): self.assertIn("team", make().mentions)
    def test_engagement(self): self.assertEqual(make().engagement, 15)
    def test_engagement_rate(self): self.assertAlmostEqual(make().engagement_rate, 0.15)
    def test_rate_falls_back_to_followers(self): self.assertAlmostEqual(make(views=0).engagement_rate, 0.015)
    def test_to_dict_roundtrip(self):
        data = make().to_dict(); self.assertEqual(Post.from_dict({k:v for k,v in data.items() if k not in ("engagement","engagement_rate")}).id, "1")
    def test_author_tiers(self):
        self.assertEqual(Author("a", followers=2_000_000).tier, "mega")
        self.assertEqual(Author("a", followers=50_000).tier, "micro")
        self.assertEqual(Author("a", followers=10).tier, "emerging")
    def test_author_ratio(self): self.assertEqual(Author("a", followers=100, following=10).follower_ratio, 10)
    def test_campaign_match_keyword(self):
        self.assertTrue(Campaign("c", keywords=["hello"]).matches(make()))
    def test_campaign_match_hashtag(self):
        self.assertTrue(Campaign("c", hashtags=["launch"]).matches(make()))
    def test_campaign_platform_filter(self):
        self.assertFalse(Campaign("c", platforms=["instagram"]).matches(make()))
    def test_campaign_date_filter(self):
        self.assertFalse(Campaign("c", starts_at="2026-02-01T00:00:00Z").matches(make()))

class TestValidation(unittest.TestCase):
    def test_valid_dict(self):
        post = validate_post_dict({"id":"9","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z"})
        self.assertEqual(post.id, "9")
    def test_missing_field(self):
        with self.assertRaises(ValidationError): validate_post_dict({"id":"9"})
    def test_bad_platform(self):
        with self.assertRaises(ValidationError):
            validate_post_dict({"id":"9","platform":"myspace","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z"})
    def test_negative_metric(self):
        with self.assertRaises(ValidationError):
            validate_post_dict({"id":"9","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z","likes":-1})
    def test_bad_url(self):
        with self.assertRaises(ValidationError):
            validate_post_dict({"id":"9","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z","url":"ftp://x"})
    def test_batch_collects_errors(self):
        valid, errors = validate_batch([
            {"id":"1","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z"},
            {"id":"1","platform":"twitter","author":"a","text":"dup","created_at":"2026-01-01T00:00:00Z"},
            {"bad": True}])
        self.assertEqual(len(valid), 1); self.assertEqual(len(errors), 2)
    def test_validate_limit(self):
        self.assertEqual(validate_limit(5), 5)
        with self.assertRaises(ValidationError): validate_limit(0)

class TestUtils(unittest.TestCase):
    def test_parse_z(self): self.assertEqual(parse_datetime("2026-01-05T09:00:00Z").hour, 9)
    def test_parse_bad(self):
        with self.assertRaises(ValueError): parse_datetime("not a date")
    def test_percent_change(self): self.assertEqual(percent_change(100, 150), 50.0)
    def test_percent_change_zero(self): self.assertEqual(percent_change(0, 5), 100.0)
    def test_slugify(self): self.assertEqual(slugify("Hello World!"), "hello-world")
    def test_clamp(self): self.assertEqual(clamp(99, 0, 10), 10)
    def test_chunked(self): self.assertEqual(chunked([1,2,3,4,5], 2), [[1,2],[3,4],[5]])
    def test_median(self): self.assertEqual(median([1,3,2]), 2.0)

if __name__ == "__main__": unittest.main()
