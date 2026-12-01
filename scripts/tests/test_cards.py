import json
import unittest
from datetime import date
from pathlib import Path

from scripts import checks, github_data, stats
from scripts.cards import hero

ROOT = Path(__file__).resolve().parents[2]


def context(dog_state="sit"):
    days = github_data.parse_calendar((Path(__file__).parent / "fixtures" / "contributions.html").read_text(encoding="utf-8"))
    today = date(2026, 12, 1)
    return {
        "profile": json.loads((ROOT / "profile.json").read_text()),
        "days": days,
        "weeks": stats.weekly_totals(days),
        "total": sum(count for _, count in days[-365:]),
        "streaks": stats.streaks(days, today),
        "repos": {"public_repos": 18, "stars": 21, "repos": {}},
        "dog_state": dog_state,
    }


class HeroTest(unittest.TestCase):
    def test_every_state_and_theme_passes_the_checks(self):
        for state in ("sit", "happy", "sleep"):
            for theme_name in ("light", "dark"):
                svg, alt = hero.render(context(state), theme_name)
                self.assertEqual(checks.check_svg(svg), [], f"{state}/{theme_name}")
                self.assertIn("Mario Perdiguero", alt)

    def test_flat_year_still_renders(self):
        ctx = context()
        ctx["weeks"] = [0] * 53
        self.assertEqual(checks.check_svg(hero.render(ctx, "dark")[0]), [])


if __name__ == "__main__":
    unittest.main()


class OtherCardsTest(unittest.TestCase):
    def test_every_card_passes_the_checks_in_both_themes(self):
        from scripts.cards import github, how, opensource, path, work
        ctx = context()
        for theme_name in ("light", "dark"):
            for module in (work, how, github, path):
                svg, alt = module.render(ctx, theme_name)
                self.assertEqual(checks.check_svg(svg), [], f"{module.__name__}/{theme_name}")
                self.assertTrue(alt)
            self.assertEqual(checks.check_svg(opensource.render_title(ctx, theme_name)[0]), [])
            cards = opensource.render(ctx, theme_name)
            self.assertEqual(len(cards), 3)
            for slug, svg, alt, url in cards:
                self.assertEqual(checks.check_svg(svg), [], f"{slug}/{theme_name}")
                self.assertTrue(url.startswith("https://github.com/"))

    def test_private_repo_is_left_out(self):
        from scripts.cards import opensource
        ctx = context()
        ctx["repos"]["repos"]["David-2357/ranquiz"] = {"stars": 0, "public": False}
        self.assertEqual([slug for slug, *_ in opensource.render(ctx, "dark")], ["safe-paws-frontend", "colette-shop-frontend"])

    def test_github_card_survives_without_repo_data(self):
        from scripts.cards import github
        ctx = context()
        ctx["repos"] = None
        svg, alt = github.render(ctx, "light")
        self.assertEqual(checks.check_svg(svg), [])
        self.assertNotIn("stars", alt)

    def test_figures_use_thousands_separator(self):
        from scripts.cards import github
        self.assertIn("12,0", github.render(context(), "dark")[1])
