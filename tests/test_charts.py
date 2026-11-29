import unittest

from sitelib import fixtures_on, load


@unittest.skipUnless(fixtures_on(), "needs tests/build_with_fixtures.sh")
class ChartPagesTest(unittest.TestCase):
    def test_raw_embed_output_verbatim(self):
        page = load("data/raw-code/index.html")
        self.assertIn('src="https://datawrapper.dwcdn.net/TEST1/2/"', page.raw)
        self.assertIn('id="datawrapper-chart-TEST1"', page.raw)
        self.assertIn("datawrapper-height", page.raw)

    def test_datawrapper_link_becomes_iframe(self):
        page = load("data/dw-link/index.html")
        self.assertEqual([f["attrs"]["src"] for f in page.find_all("iframe")], ["https://datawrapper.dwcdn.net/TEST2/1/"])
        self.assertIn("datawrapper-height", page.raw)

    def test_flourish_link_becomes_embed_iframe(self):
        page = load("data/flourish-link/index.html")
        self.assertEqual([f["attrs"]["src"] for f in page.find_all("iframe")],
                         ["https://flo.uri.sh/visualisation/123456/embed"])

    def test_chart_facts(self):
        page = load("data/raw-code/index.html")
        facts = page.nodes("dl", cls="facts")[0]
        pairs = [(d.text(), d.parent.text()) for d in page.nodes("dt", within=facts)]
        text = facts.text()
        self.assertIn("Made with Datawrapper", text)
        self.assertIn("Data Fixture source", text)
        self.assertIn("Date January 2026", text)
        self.assertTrue(pairs)
        self.assertIn("Test note.", page.text())

    def test_blank_chart_fields_leave_no_empty_elements(self):
        page = load("data/bare/index.html")
        main = page.nodes("main")[0]
        for tag in ("dd", "p", "h2", "dt"):
            self.assertEqual([n for n in page.nodes(tag, within=main) if not n.text()], [], f"empty <{tag}>")
        for label in ("Made with", "Data", "Date"):
            self.assertNotIn(label, [n.text() for n in page.nodes("dt", within=main)])

    def test_next_chart_link(self):
        page = load("data/bare/index.html")
        nxt = page.find_all("a", cls="next")
        self.assertEqual(len(nxt), 1)


@unittest.skipIf(fixtures_on(), "real content only")
class OwnerChartsTest(unittest.TestCase):
    def test_three_charts_live(self):
        checks = {
            "pfas-testing-georgia": 'id="datawrapper-chart-ZTbwv"',
            "ground-beef-prices": 'id="datawrapper-chart-HXzLU"',
            "patent-trail": 'data-src="visualisation/30649999"',
        }
        for slug, marker in checks.items():
            page = load(f"data/{slug}/index.html")
            self.assertIn(marker, page.raw, slug)

    def test_home_tiles_have_previews(self):
        home = load("index.html")
        data = home.nodes("section", id="data")[0]
        srcs = [i.attrs["src"] for i in home.nodes("img", within=data)]
        self.assertEqual(sorted(srcs), ["/assets/images/charts/ground-beef-prices.png",
                                        "/assets/images/charts/patent-trail.jpg",
                                        "/assets/images/charts/pfas-testing-georgia.png"])


@unittest.skipUnless(fixtures_on(), "needs tests/build_with_fixtures.sh")
class DataGridTest(unittest.TestCase):
    def setUp(self):
        self.home = load("index.html")
        self.data = self.home.nodes("section", id="data")[0]

    def test_data_grid_tiles(self):
        fixtures = ["/data/bare/", "/data/flourish-link/", "/data/dw-link/", "/data/raw-code/"]
        hrefs = [a.attrs["href"] for a in self.home.nodes("a", within=self.data) if a.attrs["href"] in fixtures]
        self.assertEqual(hrefs, fixtures)

    def test_tile_without_preview_has_no_img(self):
        bare = [a for a in self.home.nodes("a", within=self.data) if a.attrs["href"] == "/data/bare/"][0]
        self.assertEqual(self.home.nodes("img", within=bare), [])
        self.assertTrue(self.home.nodes(cls="no-preview", within=bare))

    def test_tile_line_built_from_present_parts(self):
        lines = [p.text() for p in self.home.nodes("p", within=self.data)]
        self.assertIn("Datawrapper, data from Fixture source", lines)
        self.assertIn("Flourish", lines)
        self.assertFalse([l for l in lines if l.startswith(",") or l.endswith("from")], lines)


if __name__ == "__main__":
    unittest.main()
