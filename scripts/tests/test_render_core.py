import unittest

from scripts import checks, pixel, theme


class PixelTest(unittest.TestCase):
    def test_flat_year_draws_a_flat_ridge(self):
        path = pixel.ridge_path([0] * 53, top=160, base=260, step=10)
        heights = {int(v) for v in __import__("re").findall(r"V(\d+)H", path)}
        self.assertEqual(heights, {260})

    def test_ridge_never_rises_above_its_top(self):
        path = pixel.ridge_path([0, 5, 900, 40, 3], top=160, base=260, step=10)
        heights = [int(v) for v in __import__("re").findall(r"V(\d+)H", path)]
        self.assertEqual(min(heights), 160)
        self.assertTrue(all(h % 5 == 0 for h in heights))

    def test_sprite_merges_runs_and_flips(self):
        svg = pixel.sprite_svg(["CC.", "..B"], {"C": "#111111", "B": "#222222"}, px=5)
        self.assertEqual(svg.count("<rect"), 2)
        self.assertIn('width="10"', svg)
        flipped = pixel.sprite_svg(["CC.", "..B"], {"C": "#111111", "B": "#222222"}, px=5, flip=True)
        self.assertIn('<rect x="5" y="0" width="10"', flipped)


class ThemeTest(unittest.TestCase):
    def test_contrast_extremes(self):
        self.assertEqual(round(theme.contrast("#000000", "#ffffff")), 21)
        self.assertEqual(theme.contrast("#777777", "#777777"), 1)

    def test_thousands_separator(self):
        self.assertEqual(theme.fmt(12042), "12,042")
        self.assertEqual(theme.fmt(86), "86")

    def test_palettes_share_keys(self):
        self.assertEqual(set(theme.PALETTES["light"]), set(theme.PALETTES["dark"]))


class CheckTest(unittest.TestCase):
    def card(self, inner):
        return theme.svg(inner, height=100)

    def test_clean_card_passes(self):
        inner = theme.text(40, 60, "Hello", 30, fill="#000000", bg="#ffffff")
        self.assertEqual(checks.check_svg(self.card(inner)), [])

    def test_small_text_is_reported(self):
        inner = theme.text(40, 60, "tiny", 18, fill="#000000", bg="#ffffff")
        self.assertTrue(any("18" in w for w in checks.check_svg(self.card(inner))))

    def test_low_contrast_is_reported(self):
        inner = theme.text(40, 60, "faint", 24, fill="#999999", bg="#bbbbbb")
        self.assertTrue(any("contraste" in w for w in checks.check_svg(self.card(inner))))

    def test_overflowing_text_is_reported(self):
        inner = theme.text(40, 60, "x" * 80, 30, fill="#000000", bg="#ffffff")
        self.assertTrue(any("ancho" in w for w in checks.check_svg(self.card(inner))))

    def test_broken_markup_is_reported(self):
        self.assertTrue(any("mal formado" in w for w in checks.check_svg("<svg><text></svg>")))


if __name__ == "__main__":
    unittest.main()
