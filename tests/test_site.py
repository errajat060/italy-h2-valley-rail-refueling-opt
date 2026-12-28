import tempfile
import unittest
from pathlib import Path

from src.build_site import build_site


class SiteTests(unittest.TestCase):
    def test_builds_real_scenarios_and_animation(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_site(Path(tmp))
            html = (Path(tmp) / "index.html").read_text(encoding="utf-8")
            for value in ("Synthetic example", "770.70", "1,332.70", "2,288.70",
                          "Zero storage", "Infeasible", "Plotly.addFrames", '"Play"', '"Pause"',
                          'rel="icon"', "TUTORIAL.md", 'aria-label="Project status"',
                          "/actions/workflows/pages.yml", "<strong>DOI</strong> not assigned",
                          'href="https://orcid.org/0009-0009-8115-8099"'):
                self.assertTrue(value in html, f"Missing page content: {value}")


if __name__ == "__main__":
    unittest.main()
