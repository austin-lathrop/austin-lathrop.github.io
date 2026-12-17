import unittest

from sitelib import fixtures_on, load, site_dir
from test_photos import photo_data, with_image


def nav_labels(page):
    nav = page.nodes("nav", cls="jump")
    return [a.text() for a in page.nodes("a", within=nav[0])]


class SectionVisibilityTest(unittest.TestCase):
    def test_nav_matches_content(self):
        home = load("index.html")
        labels = nav_labels(home)
        has_charts = (site_dir() / "data").is_dir()
        self.assertEqual("Data" in labels, has_charts, "Data link vs chart pages")
        self.assertEqual(bool(home.nodes(id="data")), has_charts, "#data section vs chart pages")
        has_photos = bool(with_image(photo_data()))
        self.assertEqual("Photo" in labels, has_photos, "Photo link vs photo data")
        self.assertEqual(bool(home.nodes(id="photo")), has_photos, "#photo section vs photo data")
        self.assertEqual(labels[0], "Writing")
        self.assertEqual(labels[-1], "About")


@unittest.skipUnless(fixtures_on(), "needs tests/build_with_fixtures.sh")
class PopulatedSectionsTest(unittest.TestCase):
    def setUp(self):
        self.home = load("index.html")

    def test_nav_shows_new_sections(self):
        self.assertEqual(nav_labels(self.home), ["Writing", "Photo", "Data", "Video", "About"])

    def sets(self):
        photo = self.home.nodes("section", id="photo")
        self.assertEqual(len(photo), 1)
        return photo[0], self.home.nodes("div", cls="photo-set", within=photo[0])

    def tiles(self, within):
        return self.home.nodes("figure", cls="tile", within=within)

    def test_sets_group_by_stripped_name_and_blank_goes_last(self):
        photo, sets = self.sets()
        self.assertEqual(len(sets), 2)
        titles = [self.home.nodes("h3", cls="set-title", within=s)[0].text() for s in sets]
        self.assertEqual(titles, ["<b>Fix</b>", "More work"])
        self.assertIn("&lt;b&gt;Fix&lt;/b&gt;", self.home.raw)
        self.assertNotIn("<b>Fix</b>", self.home.raw)
        first = [self.home.nodes("img", within=t)[0].attrs["src"] for t in self.tiles(sets[0])]
        self.assertEqual(first, ["/assets/images/photos/trail-creek.jpg", "/assets/images/photos/roof-melting-ice.jpg"])
        last = [self.home.nodes("img", within=t)[0].attrs["src"] for t in self.tiles(sets[1])]
        self.assertEqual(last, ["/assets/images/photos/jaguar-logo.jpg"])

    def test_skips_item_without_image(self):
        photo, _ = self.sets()
        self.assertEqual(len(self.tiles(photo)), 3)
        self.assertNotIn("must be skipped", photo.text())
        self.assertNotIn('src=""', self.home.raw)

    def test_caption_escaped_and_link_gets_scheme(self):
        photo, _ = self.sets()
        tiles = self.tiles(photo)
        self.assertIn("Fixture caption with &lt;b&gt;markup&lt;/b&gt;.", self.home.raw)
        self.assertNotIn("<b>markup</b>", self.home.raw)
        links = self.home.nodes("a", cls="project-link", within=tiles[0])
        self.assertEqual([a.attrs["href"] for a in links], ["https://example.com/fixture-project"])
        self.assertEqual(self.home.nodes(cls="credit-line", within=photo), [])

    def test_set_blurb_escaped_story_link_and_none_for_more_work(self):
        photo, sets = self.sets()
        first = self.home.nodes("div", cls="set-head", within=sets[0])[0]
        self.assertIn("Fixture blurb with &lt;i&gt;markup&lt;/i&gt;.", self.home.raw)
        self.assertEqual([a.attrs["href"] for a in self.home.nodes("a", cls="set-story", within=first)],
                         ["https://example.com/fixture-story"])
        last = self.home.nodes("div", cls="set-head", within=sets[1])[0]
        self.assertEqual(self.home.nodes("p", cls="set-blurb", within=last), [])
        self.assertEqual(self.home.nodes("a", cls="set-story", within=last), [])
        self.assertNotIn("must not show", self.home.raw)

    def test_image_only_tiles_have_no_caption(self):
        photo, _ = self.sets()
        for t in self.tiles(photo)[1:]:
            self.assertEqual(self.home.nodes("figcaption", within=t), [])
            self.assertEqual(self.home.nodes("img", within=t)[0].attrs.get("alt"), "")

    def test_video_embeds(self):
        video = self.home.nodes("section", id="video")[0]
        srcs = [f.attrs.get("src") for f in self.home.nodes("iframe", within=video)]
        self.assertIn("https://www.youtube-nocookie.com/embed/abc123XYZ_9", srcs)
        self.assertIn("https://player.vimeo.com/video/76979871", srcs)
        self.assertIn("https://www.youtube-nocookie.com/embed/shortID42", srcs)
        self.assertEqual(len(srcs), 3, "a non-YouTube/Vimeo link must not become an iframe")
        links = [a for a in self.home.nodes("a", within=video) if a.attrs.get("href") == "https://example.com/videos/before-the-storm"]
        self.assertEqual([a.text() for a in links], ["Watch Before the Storm"])

    def test_blank_video_fields_leave_no_empty_elements(self):
        video = self.home.nodes("section", id="video")[0]
        for tag in ("dd", "p", "dt", "h4"):
            empty = [n for n in self.home.nodes(tag, within=video) if not n.text()]
            self.assertEqual(empty, [], f"empty <{tag}> in Video section")
        self.assertNotIn(", 2026", [n.text()[:6] for n in self.home.nodes("p", within=video)])

    def test_lead_video_first(self):
        video = self.home.nodes("section", id="video")[0]
        lead = self.home.nodes("div", cls="video-lead", within=video)
        self.assertEqual(len(lead), 1)
        self.assertIn("Rising Rent, Empty Rooms", lead[0].text())


if __name__ == "__main__":
    unittest.main()
