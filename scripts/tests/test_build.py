import json
import shutil
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from scripts import build, github_data

ROOT = Path(__file__).resolve().parents[2]
TODAY = date(2026, 12, 1)
DAYS = github_data.parse_calendar((Path(__file__).parent / "fixtures" / "contributions.html").read_text(encoding="utf-8"))
REPOS = {"public_repos": 18, "stars": 21, "repos": {}}


def broken(*_):
    raise OSError("sin red")


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copy(ROOT / "profile.json", self.root / "profile.json")
        (self.root / "scripts").mkdir()

    def run_build(self, argv=(), today=TODAY, calendar=lambda user: DAYS, repos=lambda user, token: json.loads(json.dumps(REPOS)),
                  repo=lambda name, token: {"stars": 1, "public": True}):
        return build.main(list(argv), root=self.root, today=today, fetch_calendar=calendar, fetch_repos=repos, fetch_repo=repo)

    def snapshot(self):
        return {str(f.relative_to(self.root)): f.read_bytes() for f in self.root.rglob("*") if f.is_file()}

    def test_writes_cards_readme_and_state(self):
        self.assertEqual(self.run_build(["--check"]), 0)
        names = {f.name for f in (self.root / "assets").iterdir()}
        self.assertIn("hero-dark.svg", names)
        self.assertIn("repo-ranquiz-light.svg", names)
        self.assertEqual(len(names), 16)
        text = (self.root / "README.md").read_text()
        self.assertIn("prefers-color-scheme: dark", text)
        self.assertTrue(text.rstrip().endswith('<a href="https://linkedin.com/in/mario-perdiguero-barrera/">LinkedIn</a></p>'))
        self.assertNotIn("Pixel art drawn", text)
        self.assertIn('href="https://github.com/David-2357/ranquiz"', text)
        self.assertNotIn("SAFA", text)

    def test_second_run_changes_nothing(self):
        self.run_build()
        before = self.snapshot()
        self.run_build()
        self.assertEqual(before, self.snapshot())

    def test_calendar_failure_falls_back_to_saved_data(self):
        self.run_build(today=TODAY - timedelta(days=1))
        self.assertEqual(self.run_build(calendar=broken), 0)
        self.assertTrue((self.root / "assets" / "hero-dark.svg").exists())

    def test_fallback_judges_sandy_on_the_day_the_data_was_read(self):
        partial = DAYS[:-1] + [(DAYS[-1][0], 0)]
        self.run_build(calendar=lambda user: partial)
        fresh = (self.root / "README.md").read_text()
        self.assertEqual(self.run_build(today=TODAY + timedelta(days=1), calendar=broken), 0)
        self.assertEqual(fresh, (self.root / "README.md").read_text())
        self.assertIn("sits watching", fresh)

    def test_stale_data_draws_but_fails_the_run(self):
        self.run_build(today=TODAY - timedelta(days=4))
        self.assertEqual(self.run_build(calendar=broken), 1)
        self.assertTrue((self.root / "README.md").exists())

    def test_no_calendar_and_no_state_writes_nothing(self):
        self.assertEqual(self.run_build(calendar=broken), 1)
        self.assertFalse((self.root / "README.md").exists())

    def test_repo_api_failure_keeps_the_run_green(self):
        self.assertEqual(self.run_build(repos=broken), 0)
        alt = (self.root / "README.md").read_text()
        self.assertNotIn("public repos", alt)
        self.assertIn("contributions", alt)

    def test_private_repo_card_is_dropped(self):
        self.run_build(repo=lambda name, token: {"stars": 0, "public": name != "David-2357/ranquiz"})
        self.assertFalse((self.root / "assets" / "repo-ranquiz-dark.svg").exists())
        self.assertNotIn("ranquiz", (self.root / "README.md").read_text())

    def test_offline_uses_saved_data_only(self):
        self.run_build()
        self.assertEqual(self.run_build(["--offline"], calendar=broken, repos=broken), 0)


if __name__ == "__main__":
    unittest.main()
