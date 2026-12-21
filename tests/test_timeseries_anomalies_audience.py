import unittest
from social_analytics import sample_posts
from social_analytics.timeseries import daily_series, fill_missing_days, rolling_average, peak_day, weekday_distribution, hour_distribution, best_posting_hours, growth
from social_analytics.anomalies import detect_anomalies, iqr_outliers, engagement_distribution, z_scores
from social_analytics.audience import author_profiles, tier_breakdown, reach_estimate, follower_growth
from social_analytics.planner import posting_cadence, recommendations, weekly_plan

class TestTimeseries(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_daily_series_sorted(self):
        days = [r["date"] for r in daily_series(self.posts)]; self.assertEqual(days, sorted(days))
    def test_fill_missing(self):
        filled = fill_missing_days([{"date":"2026-01-01","posts":1,"engagement":5,"views":9},
                                    {"date":"2026-01-03","posts":2,"engagement":6,"views":9}])
        self.assertEqual(len(filled), 3); self.assertEqual(filled[1]["posts"], 0)
    def test_rolling_average(self): self.assertEqual(rolling_average([3,6,9], 3), [3.0, 4.5, 6.0])
    def test_rolling_bad_window(self):
        with self.assertRaises(ValueError): rolling_average([1], 0)
    def test_peak_day(self): self.assertEqual(peak_day(self.posts)["date"], "2026-01-08")
    def test_weekday_distribution_len(self): self.assertEqual(len(weekday_distribution(self.posts)), 7)
    def test_hour_distribution_len(self): self.assertEqual(len(hour_distribution(self.posts)), 24)
    def test_best_hours(self): self.assertTrue(best_posting_hours(self.posts))
    def test_growth_keys(self): self.assertIn("percent_change", growth(self.posts))

class TestAnomalies(unittest.TestCase):
    def test_detect_spike(self):
        found = detect_anomalies(sample_posts(), threshold=1.5)
        self.assertTrue(any(r["post_id"] == "8" for r in found))
    def test_z_scores_constant(self): self.assertEqual(z_scores([5,5,5]), [0.0,0.0,0.0])
    def test_iqr_outliers(self): self.assertIn(1000, iqr_outliers([1,2,3,4,5,1000]))
    def test_distribution(self):
        d = engagement_distribution(sample_posts()); self.assertLess(d["min"], d["max"])

class TestAudiencePlanner(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_author_profiles(self):
        profiles = author_profiles(self.posts)
        self.assertEqual(profiles[0]["handle"], "creator_lee")
    def test_tier_breakdown(self): self.assertTrue(tier_breakdown(self.posts))
    def test_reach(self): self.assertGreater(reach_estimate(self.posts)["potential_reach"], 0)
    def test_follower_growth(self): self.assertEqual(follower_growth(100, 150)["absolute"], 50)
    def test_cadence(self): self.assertEqual(posting_cadence(self.posts)["posts"], 12)
    def test_recommendations(self): self.assertTrue(recommendations(self.posts))
    def test_recommendations_empty(self): self.assertTrue(recommendations([]))
    def test_weekly_plan(self): self.assertEqual(len(weekly_plan(self.posts, 5)), 5)

if __name__ == "__main__": unittest.main()
