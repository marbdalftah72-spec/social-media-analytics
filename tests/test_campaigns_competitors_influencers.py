import unittest
from social_analytics import sample_posts
from social_analytics.models import Campaign
from social_analytics.campaigns import campaign_report, compare_campaigns, unattributed_posts
from social_analytics.competitors import share_of_voice, leader, brand_mentions
from social_analytics.influencers import rank_influencers, most_efficient, collaboration_shortlist

class TestCampaigns(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_campaign_report(self):
        report = campaign_report(Campaign("Launch", hashtags=["launch"], goal_engagement=1000), self.posts)
        self.assertGreaterEqual(report["matched_posts"], 2)
        self.assertIsNotNone(report["goal_progress"])
    def test_compare_sorted(self):
        reports = compare_campaigns([Campaign("A", keywords=["analytics"]), Campaign("B", keywords=["zzzz"])], self.posts)
        self.assertEqual(reports[0]["campaign"]["name"], "A")
    def test_unattributed(self):
        rows = unattributed_posts([Campaign("A", keywords=["analytics"])], self.posts)
        self.assertLess(len(rows), len(self.posts))

class TestCompetitors(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_share_of_voice(self):
        rows = share_of_voice(self.posts, ["acme", "rivalco"])
        self.assertEqual(rows[0]["brand"], "acme")
        self.assertAlmostEqual(sum(r["share"] for r in rows), 1.0, places=3)
    def test_leader(self): self.assertEqual(leader(self.posts, ["acme", "rivalco"])["brand"], "acme")
    def test_brand_mentions(self): self.assertTrue(brand_mentions(self.posts, ["acme"])["acme"])
    def test_leader_none(self): self.assertIsNone(leader(self.posts, ["nonexistentbrand"]))

class TestInfluencers(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_rank(self): self.assertTrue(rank_influencers(self.posts))
    def test_rank_min_followers(self):
        self.assertTrue(all(r["followers"] >= 100000 for r in rank_influencers(self.posts, min_followers=100000)))
    def test_most_efficient(self): self.assertTrue(most_efficient(self.posts))
    def test_shortlist_tiers(self):
        rows = collaboration_shortlist(self.posts)
        self.assertTrue(all(r["tier"] in ("nano", "micro") for r in rows))

if __name__ == "__main__": unittest.main()
