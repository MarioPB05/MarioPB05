import unittest
from datetime import date, timedelta
from pathlib import Path

from scripts import github_data, stats

FIXTURE = Path(__file__).parent / "fixtures" / "contributions.html"


def series(counts, end):
    start = end - timedelta(days=len(counts) - 1)
    return [(start + timedelta(days=i), c) for i, c in enumerate(counts)]


class ParseCalendarTest(unittest.TestCase):
    def test_reads_every_day_in_order(self):
        days = github_data.parse_calendar(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(len(days), 367)
        self.assertEqual(days, sorted(days))
        self.assertEqual(days[-1][0], date(2026, 12, 1))
        self.assertEqual(dict(days)[date(2026, 10, 15)], 523)
        self.assertEqual(dict(days)[date(2026, 11, 21)], 0)
        self.assertTrue(12000 < sum(c for _, c in days) < 12200)

    def test_rejects_a_page_without_calendar(self):
        with self.assertRaises(ValueError):
            github_data.parse_calendar("<html><body>Sign in</body></html>")


    def test_rejects_tooltips_it_cannot_read(self):
        html = FIXTURE.read_text(encoding="utf-8").replace(" contributions on ", " contribuciones el ").replace(" contribution on ", " contribución el ")
        with self.assertRaises(ValueError):
            github_data.parse_calendar(html)


class StatsTest(unittest.TestCase):
    today = date(2026, 12, 1)

    def test_weekly_totals_group_from_sunday(self):
        days = series([1] * 14, date(2026, 11, 28))
        self.assertEqual(stats.weekly_totals(days), [7, 7])

    def test_streak_survives_an_empty_today(self):
        days = series([0, 3, 2, 5, 0], self.today)
        self.assertEqual(stats.streaks(days, self.today), (3, 3))

    def test_streak_counts_today_when_it_has_work(self):
        days = series([0, 3, 2, 5, 1], self.today)
        self.assertEqual(stats.streaks(days, self.today), (4, 4))

    def test_longest_streak_is_kept_after_a_break(self):
        days = series([1, 1, 1, 1, 0, 1, 0], self.today)
        self.assertEqual(stats.streaks(days, self.today), (1, 4))

    def test_dog_sleeps_after_an_empty_yesterday(self):
        days = series([4, 0, 9], self.today)
        self.assertEqual(stats.dog_state(days, self.today, {"happy_streak": 7}), "sleep")

    def test_dog_sits_after_one_contribution(self):
        days = series([0, 1, 0], self.today)
        self.assertEqual(stats.dog_state(days, self.today, {"happy_streak": 7}), "sit")

    def test_dog_is_happy_on_a_week_long_streak(self):
        days = series([0] + [2] * 7 + [0], self.today)
        self.assertEqual(stats.dog_state(days, self.today, {"happy_streak": 7}), "happy")

    def test_work_done_today_does_not_change_the_dog(self):
        days = series([0, 0, 40], self.today)
        self.assertEqual(stats.dog_state(days, self.today, {"happy_streak": 7}), "sleep")

    def test_all_zero_year(self):
        days = series([0] * 30, self.today)
        self.assertEqual(stats.streaks(days, self.today), (0, 0))
        self.assertEqual(stats.dog_state(days, self.today, {"happy_streak": 7}), "sleep")


if __name__ == "__main__":
    unittest.main()
