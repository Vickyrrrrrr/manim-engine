"""Unit tests for engine/style.py color resolution."""
import unittest

from engine import style


class TestStyleResolution(unittest.TestCase):

    def test_named_colors(self):
        self.assertEqual(style.resolve_color("yellow"), style.YELLOW)
        self.assertEqual(style.resolve_color("blue"), style.BLUE)
        self.assertEqual(style.resolve_color("white"), style.WHITE)
        self.assertEqual(style.resolve_color("gray"), style.GRAY)
        self.assertEqual(style.resolve_color("grey"), style.GRAY)

    def test_hex_color(self):
        self.assertEqual(style.resolve_color("#FF5733"), "#FF5733")

    def test_none_color_default(self):
        self.assertEqual(style.resolve_color(None), style.WHITE)

    def test_style_dict_resolution(self):
        s = style.resolve_style({"heading": "blue", "custom": "#123456"})
        self.assertEqual(s["heading"], style.BLUE)
        self.assertEqual(s["custom"], "#123456")
        self.assertEqual(s["accent"], style.BLUE)


if __name__ == "__main__":
    unittest.main()
