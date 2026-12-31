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
            self.assertTrue((Path(tmp) / "plotly.min.js").is_file())
            for code, words in (("de", ("770,70", "Nicht lösbar", '"Erzeugung"', '"Wasserstoff (kg)"', '"Stunde "')), ("it", ("770,70", "Non risolvibile", '"Produzione"', '"Idrogeno (kg)"', '"Ora "'))):
                page = (Path(tmp) / code / "index.html").read_text(encoding="utf-8")
                for value in (f'<html lang="{code}">', 'src="../plotly.min.js"', *words):
                    self.assertTrue(value in page, f"Missing in {code}: {value}")


if __name__ == "__main__":
    unittest.main()
