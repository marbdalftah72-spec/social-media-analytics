import json, tempfile, unittest
from pathlib import Path
from social_analytics import sample_posts, PostStore
from social_analytics.ingest import parse_json, parse_csv
from social_analytics.export import posts_to_csv, posts_to_json, write_export, summary_to_markdown_table
from social_analytics.search import search_posts, paginate
from social_analytics.validation import ValidationError

class TestStore(unittest.TestCase):
    def setUp(self): self.store = PostStore(sample_posts())
    def test_len(self): self.assertEqual(len(self.store), 12)
    def test_get(self): self.assertEqual(self.store.get("8").platform, "tiktok")
    def test_contains(self): self.assertIn("1", self.store)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValidationError): self.store.add(sample_posts()[0])
    def test_replace(self):
        self.store.add(sample_posts()[0], replace=True); self.assertEqual(len(self.store), 12)
    def test_remove(self):
        self.assertTrue(self.store.remove("1")); self.assertFalse(self.store.remove("1"))
    def test_filter_platform(self):
        self.assertTrue(all(p.platform == "twitter" for p in self.store.filter(platform="twitter")))
    def test_filter_hashtag(self):
        self.assertTrue(self.store.filter(hashtag="#analytics"))
    def test_filter_keyword(self):
        self.assertTrue(self.store.filter(keyword="dashboard"))
    def test_persistence_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "store.json"; self.store.save(path)
            loaded = PostStore.load(path); self.assertEqual(len(loaded), 12)
            self.assertEqual(loaded.get("8").likes, 5000)

class TestIngestExport(unittest.TestCase):
    def test_parse_json_list(self):
        posts, errors = parse_json(json.dumps([{"id":"1","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z","likes":"5"}]))
        self.assertEqual(len(posts), 1); self.assertEqual(posts[0].likes, 5); self.assertEqual(errors, [])
    def test_parse_json_wrapped(self):
        posts, _ = parse_json('{"posts":[{"id":"1","platform":"twitter","author":"a","text":"hi","created_at":"2026-01-01T00:00:00Z"}]}')
        self.assertEqual(len(posts), 1)
    def test_parse_csv(self):
        text = "id,platform,author,text,created_at,likes\n1,twitter,a,hello world,2026-01-01T00:00:00Z,7\n"
        posts, errors = parse_csv(text); self.assertEqual(posts[0].likes, 7)
    def test_parse_csv_bad_row_collected(self):
        text = "id,platform,author,text,created_at\n1,nope,a,hi,2026-01-01T00:00:00Z\n"
        posts, errors = parse_csv(text); self.assertEqual(len(posts), 0); self.assertEqual(len(errors), 1)
    def test_export_csv_header(self): self.assertTrue(posts_to_csv(sample_posts()).startswith("id,platform"))
    def test_export_json(self): self.assertEqual(len(json.loads(posts_to_json(sample_posts()))), 12)
    def test_write_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_export(sample_posts(), Path(tmp) / "out.csv"); self.assertTrue(path.exists())
    def test_write_export_bad_suffix(self):
        with self.assertRaises(ValueError): write_export(sample_posts(), "out.txt")
    def test_markdown_table(self): self.assertIn("| posts | 12 |", summary_to_markdown_table({"posts": 12}))

class TestSearch(unittest.TestCase):
    def setUp(self): self.posts = sample_posts()
    def test_keyword_search(self): self.assertTrue(search_posts(self.posts, "dashboard"))
    def test_platform_filter(self):
        self.assertTrue(all(p.platform == "twitter" for p in search_posts(self.posts, platform="twitter")))
    def test_min_engagement(self):
        self.assertTrue(all(p.engagement >= 1000 for p in search_posts(self.posts, min_engagement=1000)))
    def test_sentiment_filter(self):
        self.assertTrue(search_posts(self.posts, sentiment="negative"))
    def test_sort_engagement(self):
        rows = search_posts(self.posts, sort="engagement"); self.assertEqual(rows[0].id, "8")
    def test_bad_sort(self):
        with self.assertRaises(ValueError): search_posts(self.posts, sort="nope")
    def test_paginate(self):
        page = paginate(list(range(25)), page=2, per_page=10)
        self.assertEqual(page["items"], list(range(10, 20))); self.assertEqual(page["pages"], 3)

if __name__ == "__main__": unittest.main()
