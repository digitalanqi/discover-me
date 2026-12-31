import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location(
    "audit", os.path.join(ROOT, "skills", "discover-me", "scripts", "audit.py"))
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)

BEFORE = os.path.join(ROOT, "examples", "rowan-vale", "before")
AFTER = os.path.join(ROOT, "examples", "rowan-vale", "after")


def by_id(result):
    return {c["id"]: c for c in result["checks"]}


class ExampleSites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = audit.run_audit(BEFORE)
        cls.after = audit.run_audit(AFTER)

    def test_points_add_up_to_100(self):
        self.assertEqual(self.before["max"], 100)
        self.assertEqual(sum(g["points"] for g in self.before["groups"].values()), 100)

    def test_javascript_only_site_scores_low(self):
        checks = by_id(self.before)
        self.assertLess(self.before["score"], 30)
        self.assertEqual(checks["text"]["status"], "fail")
        self.assertEqual(checks["robots"]["status"], "fail")
        self.assertEqual(checks["contact"]["status"], "fail")
        self.assertEqual(checks["person"]["status"], "fail")

    def test_missing_robots_does_not_count_as_blocking(self):
        self.assertEqual(by_id(self.before)["answer-bots"]["status"], "pass")

    def test_edited_site_passes_every_check(self):
        failed = [c["id"] for c in self.after["checks"] if c["status"] != "pass"]
        self.assertEqual(failed, [])
        self.assertEqual(self.after["score"], 100)

    def test_inner_pages_are_found_through_sitemap(self):
        paths = {p["path"] for p in self.after["pages"]}
        self.assertIn("/work/intake-redesign/", paths)
        self.assertIn("/cv/", paths)

    def test_compare_reports_both_scores(self):
        text = audit.render_compare(self.before, self.after)
        self.assertIn(f"{self.before['score']} \u2192 {self.after['score']}", text)

    def test_text_export_writes_one_file_per_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = audit.dump_text(AFTER, tmp)
            self.assertEqual(len(files), 3)
            with open(os.path.join(tmp, "home.txt"), encoding="utf-8") as handle:
                self.assertIn("Rowan Vale", handle.read())


class Rules(unittest.TestCase):
    def site(self, files):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name, body in files.items():
            path = os.path.join(tmp.name, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(body)
        return tmp.name

    def test_blocking_an_answer_bot_fails(self):
        root = self.site({"index.html": "<html><body><h1>x</h1></body></html>",
                          "robots.txt": "User-agent: ChatGPT-User\nDisallow: /\n"})
        check = by_id(audit.run_audit(root))["answer-bots"]
        self.assertEqual(check["status"], "fail")
        self.assertIn("ChatGPT-User", check["detail"])

    def test_blocking_only_training_bots_passes(self):
        root = self.site({"index.html": "<html><body><h1>x</h1></body></html>",
                          "robots.txt": "User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"})
        result = audit.run_audit(root)
        self.assertEqual(by_id(result)["answer-bots"]["status"], "pass")
        self.assertTrue(any("GPTBot" in note for note in result["notes"]))

    def test_obfuscated_email_is_not_a_contact(self):
        html = ('<html><body><h1>x</h1><a href="/cdn-cgi/l/email-protection" class="__cf_email__">'
                '[email protected]</a></body></html>')
        check = by_id(audit.run_audit(self.site({"index.html": html})))["contact"]
        self.assertEqual(check["status"], "fail")
        self.assertIn("obfuscation", check["detail"])

    def test_structured_name_must_be_visible(self):
        html = ('<html><head><script type="application/ld+json">{"@type":"Person","name":"Jo Doe"}</script>'
                '</head><body><h1>Portfolio</h1></body></html>')
        checks = by_id(audit.run_audit(self.site({"index.html": html})))
        self.assertEqual(checks["person"]["status"], "pass")
        self.assertEqual(checks["name-visible"]["status"], "fail")

    def test_dead_sitemap_entry_is_reported(self):
        root = self.site({
            "index.html": "<html><body><h1>x</h1></body></html>",
            "sitemap.xml": '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                           '<url><loc>https://a.example/</loc></url><url><loc>https://a.example/gone/</loc></url></urlset>',
        })
        check = by_id(audit.run_audit(root))["sitemap-pages"]
        self.assertEqual(check["status"], "partial")
        self.assertIn("/gone/", check["detail"])

    def test_folder_without_home_page_is_an_error_not_a_score(self):
        with self.assertRaises(SystemExit):
            audit.run_audit(self.site({"notes.txt": "nothing here"}))

    def test_chinese_text_is_counted(self):
        self.assertGreaterEqual(audit.count_words("我是一名产品设计师，住在上海。" * 30), 150)


if __name__ == "__main__":
    unittest.main()
