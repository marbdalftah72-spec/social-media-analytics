import unittest
from social_analytics import sample_posts
from social_analytics.metrics import totals, averages, by_platform, by_author, top_posts, virality_score, engagement_mix
from social_analytics.sentiment import analyze_text, sentiment_summary, most_positive
from social_analytics.topics import hashtag_frequency, mention_frequency, keyword_frequency, hashtag_cooccurrence, hashtag_engagement

class TestMetrics(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_totals_posts(self): self.assertEqual(totals(self.posts)["posts"], 12)
    def test_totals_engagement_sum(self):
        t = totals(self.posts); self.assertEqual(t["engagement"], t["likes"]+t["shares"]+t["comments"])
    def test_averages_positive(self): self.assertGreater(averages(self.posts)["avg_engagement"], 0)
    def test_by_platform_keys(self): self.assertIn("twitter", by_platform(self.posts))
    def test_by_platform_share_sums(self):
        self.assertAlmostEqual(sum(r["share_of_posts"] for r in by_platform(self.posts).values()), 1.0, places=3)
    def test_by_author_sorted(self):
        rows = by_author(self.posts); self.assertEqual(rows[0]["author"], "acme")
    def test_top_posts_limit(self): self.assertEqual(len(top_posts(self.posts, 3)), 3)
    def test_top_post_is_tiktok(self): self.assertEqual(top_posts(self.posts, 1)[0].id, "8")
    def test_top_posts_bad_key(self):
        with self.assertRaises(ValueError): top_posts(self.posts, key="nope")
    def test_virality_range(self):
        for p in self.posts: self.assertTrue(0 <= virality_score(p) <= 100)
    def test_engagement_mix_sums(self): self.assertAlmostEqual(sum(engagement_mix(self.posts).values()), 1.0, places=3)
    def test_empty_totals(self): self.assertEqual(totals([])["posts"], 0)

class TestSentiment(unittest.TestCase):
    def test_positive(self): self.assertEqual(analyze_text("I love this great product")["label"], "positive")
    def test_negative(self): self.assertEqual(analyze_text("terrible awful broken")["label"], "negative")
    def test_neutral(self): self.assertEqual(analyze_text("the report is ready")["label"], "neutral")
    def test_negation_flips(self): self.assertEqual(analyze_text("this is not good")["label"], "negative")
    def test_intensifier(self):
        self.assertGreaterEqual(abs(analyze_text("very great")["raw_score"]), abs(analyze_text("great")["raw_score"]))
    def test_summary_counts(self):
        s = sentiment_summary(sample_posts())
        self.assertEqual(sum(s["counts"].values()), 12)
    def test_most_positive(self): self.assertEqual(len(most_positive(sample_posts(), 2)), 2)

class TestTopics(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_hashtag_frequency(self):
        tags = {r["hashtag"]: r["count"] for r in hashtag_frequency(self.posts)}
        self.assertGreaterEqual(tags["analytics"], 5)
    def test_mention_frequency(self):
        self.assertIn("acme", {r["mention"] for r in mention_frequency(self.posts)})
    def test_keyword_frequency(self): self.assertTrue(keyword_frequency(self.posts))
    def test_cooccurrence(self):
        pairs = [tuple(r["pair"]) for r in hashtag_cooccurrence(self.posts)]
        self.assertIn(("analytics", "launch"), pairs)
    def test_hashtag_engagement_sorted(self):
        rows = hashtag_engagement(self.posts)
        self.assertGreaterEqual(rows[0]["avg_engagement"], rows[-1]["avg_engagement"])

if __name__ == "__main__": unittest.main()
