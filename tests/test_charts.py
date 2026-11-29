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
        self.assertEqual(nxt[0]["attrs"]["href"], "/data/flourish-link/")


if __name__ == "__main__":
    unittest.main()
