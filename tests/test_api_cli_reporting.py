import io, json, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
from social_analytics import SocialAnalyticsAPI, sample_posts, Config
from social_analytics.reporting import build_dashboard, render_markdown, render_html, render_text
from social_analytics.cli import main
from social_analytics.sample_data import sample_dicts

class TestReporting(unittest.TestCase):
    def setUp(self): self.dash = build_dashboard(sample_posts(), brand="Acme")
    def test_dashboard_sections(self):
        for key in ("totals","by_platform","sentiment","hashtags","recommendations","daily_series"):
            self.assertIn(key, self.dash)
    def test_markdown(self):
        text = render_markdown(self.dash); self.assertIn("# Social Media Analytics — Acme", text)
    def test_html_escapes(self):
        dash = build_dashboard(sample_posts(), brand="<b>Acme</b>")
        self.assertIn("&lt;b&gt;", render_html(dash))
    def test_text_report(self): self.assertIn("Posts: 12", render_text(self.dash))

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.api = SocialAnalyticsAPI(config=Config(brand="Acme"))
        self.api.store.add_many(sample_posts())
    def test_health(self):
        status, body = self.api.handle_request("GET", "/health")
        self.assertEqual(status, 200); self.assertEqual(body["posts"], 12)
    def test_dashboard_route(self):
        status, body = self.api.handle_request("GET", "/dashboard")
        self.assertEqual(body["totals"]["posts"], 12)
    def test_add_post_route(self):
        status, body = self.api.handle_request("POST", "/posts",
            {"id":"99","platform":"twitter","author":"acme","text":"great news","created_at":"2026-01-13T09:00:00Z"})
        self.assertEqual(status, 201); self.assertEqual(body["id"], "99")
    def test_add_invalid_post_400(self):
        status, body = self.api.handle_request("POST", "/posts", {"id":"x"})
        self.assertEqual(status, 400); self.assertIn("error", body)
    def test_get_and_delete_post(self):
        self.assertEqual(self.api.handle_request("GET", "/posts/1")[0], 200)
        self.assertEqual(self.api.handle_request("DELETE", "/posts/1")[0], 200)
        self.assertEqual(self.api.handle_request("GET", "/posts/1")[0], 404)
    def test_search_route(self):
        status, body = self.api.handle_request("GET", "/search?q=dashboard")
        self.assertTrue(body["results"])
    def test_competitors_route(self):
        status, body = self.api.handle_request("GET", "/competitors?brands=acme,rivalco")
        self.assertEqual(status, 200); self.assertTrue(body["share_of_voice"])
    def test_competitors_requires_brands(self):
        self.assertEqual(self.api.handle_request("GET", "/competitors")[0], 400)
    def test_unknown_route_404(self):
        self.assertEqual(self.api.handle_request("GET", "/nope")[0], 404)
    def test_ingest_route(self):
        api = SocialAnalyticsAPI()
        status, body = api.handle_request("POST", "/ingest", {"posts": sample_dicts()})
        self.assertEqual(body["added"], 12)
    def test_report_formats(self):
        self.assertIn("Acme", self.api.report("markdown"))
        self.assertIn("<html", self.api.report("html"))
    def test_campaign_method(self):
        report = self.api.campaign({"name":"Launch","hashtags":["launch"]})
        self.assertGreaterEqual(report["matched_posts"], 2)

class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer): code = main(argv)
        return code, buffer.getvalue()
    def test_demo(self):
        code, out = self.run_cli(["demo"]); self.assertEqual(code, 0); self.assertIn("Posts analysed", out)
    def test_demo_json(self):
        code, out = self.run_cli(["demo", "--format", "json"])
        self.assertEqual(json.loads(out)["totals"]["posts"], 12)
    def test_stats_sample(self):
        code, out = self.run_cli(["stats"]); self.assertEqual(json.loads(out)["totals"]["posts"], 12)
    def test_analyze_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "posts.json"; path.write_text(json.dumps(sample_dicts()))
            code, out = self.run_cli(["analyze", str(path), "--format", "text"])
            self.assertEqual(code, 0); self.assertIn("Posts: 12", out)
    def test_search_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "posts.json"; path.write_text(json.dumps(sample_dicts()))
            code, out = self.run_cli(["search", str(path), "dashboard"])
            self.assertTrue(json.loads(out))
    def test_missing_file_error_code(self):
        code, _ = self.run_cli(["analyze", "/tmp/does-not-exist-xyz.json"])
        self.assertEqual(code, 2)

if __name__ == "__main__": unittest.main()
