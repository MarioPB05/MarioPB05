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
