"""Visual token and generated-mark checks; not a substitute for human visual QA."""
from pathlib import Path
import unittest
from performance_lab.theme import BASE_STYLE, PALETTE, accent, icon, evolution_mark
from performance_lab.wellness import evaluate_wellness,read_wellness
from performance_lab.mentor import render_wellness_page

ROOT=Path(__file__).resolve().parents[1]


def luminance(value):
    rgb=[int(value[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in rgb]
    return sum(weight*v for weight,v in zip((0.2126,0.7152,0.0722),linear))


def contrast(a,b):
    l1,l2=sorted((luminance(a),luminance(b)))
    return (l2+0.05)/(l1+0.05)


class ThemeTests(unittest.TestCase):
    def test_metric_palette_has_readable_text_contrast(self):
        for key,color in PALETTE.items():
            with self.subTest(key=key,color=color):
                self.assertGreaterEqual(contrast(color,"#f7f9fc"),4.5)
        self.assertGreaterEqual(contrast("#526579","#f7f9fc"),4.5)

    def test_all_metric_icons_are_inline_and_decorative(self):
        for key in PALETTE:
            markup=icon(key)
            self.assertIn('aria-hidden="true"',markup)
            self.assertIn(accent(key),markup)
            self.assertNotIn("href=",markup)
        self.assertIn('aria-label="Evolution Performance mark"',evolution_mark())

    def test_light_theme_and_metric_charts_exist_in_real_report(self):
        html=render_wellness_page(evaluate_wellness(read_wellness(ROOT/"data"/"wellness_demo.json")))
        self.assertIn("color-scheme:light",html)
        self.assertIn('class="evolution-mark"',html)
        self.assertIn('class="metric-icon"',html)
        self.assertIn('stroke="'+accent("sleep_hours")+'" stroke-width="2.5"',html)
        self.assertIn("min-height:44px",html)
        self.assertIn("focus-visible",BASE_STYLE)


if __name__=="__main__":
    unittest.main()
