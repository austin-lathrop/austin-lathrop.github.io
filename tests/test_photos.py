import json
import subprocess
import unittest

from sitelib import ROOT, fixtures_on, load, site_dir

PHOTO_DIR = ROOT / "assets" / "images" / "photos"


def png_chunks(data: bytes):
    i, out = 8, []
    while i + 8 <= len(data):
        length = int.from_bytes(data[i:i + 4], "big")
        out.append(data[i + 4:i + 8])
        i += 12 + length
    return out


def photo_data():
    """The photo list the build used: the fixture copy when fixtures are on and it exists."""
    path = ROOT / "tests" / "fixtures" / "_data" / "photos.yml"
    if not (fixtures_on() and path.exists()):
        path = ROOT / "_data" / "photos.yml"
    if not path.exists():
        return []
    out = subprocess.run(["ruby", "-ryaml", "-rjson", "-e", "puts JSON.dump(YAML.load_file(ARGV[0]) || [])", str(path)],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def with_image(items):
    return [p for p in items if isinstance(p, dict) and str(p.get("image") or "").strip()]


class PhotoFilesTest(unittest.TestCase):
    def test_no_metadata(self):
        files = sorted(p for p in PHOTO_DIR.iterdir() if p.is_file()) if PHOTO_DIR.is_dir() else []
        self.assertTrue(files, "no photo files")
        for f in files:
            data = f.read_bytes()
            if f.suffix.lower() in (".jpg", ".jpeg"):
                self.assertNotIn(b"Exif\x00\x00", data, f.name)
                self.assertNotIn(b"http://ns.adobe.com/xap", data, f.name)
            elif f.suffix.lower() == ".png":
                for bad in (b"eXIf", b"tEXt", b"iTXt", b"zTXt"):
                    self.assertNotIn(bad, png_chunks(data), f"{f.name} has {bad!r}")
            elif f.suffix.lower() == ".webp":
                self.assertNotIn(b"EXIF", data[:4096] + data[-65536:], f.name)
                self.assertNotIn(b"XMP ", data[:4096] + data[-65536:], f.name)
            elif f.suffix.lower() != ".gif":
                self.fail(f"unexpected file type {f.name}")

    def test_every_listed_image_exists(self):
        for p in with_image(photo_data()):
            if fixtures_on():
                break
            self.assertTrue((ROOT / p["image"].lstrip("/")).is_file(), p["image"])


SET_ORDER = ["Cam Ranches", "Athens public safety", "UGA Miracle Dance Marathon", "Plowshare Tea", "Athens de-icing", "Design"]


class PhotoSetsTest(unittest.TestCase):
    def setUp(self):
        self.home = load("index.html")
        self.items = with_image(photo_data())
        if not self.items:
            self.skipTest("no photos")
        self.section = self.home.nodes("section", id="photo")[0]

    def tiles(self):
        return self.home.nodes("figure", cls="tile", within=self.section)

    def test_sets_in_first_appearance_order(self):
        if fixtures_on():
            self.skipTest("real data only")
        titles = [h.text() for h in self.home.nodes("h3", cls="set-title", within=self.section)]
        self.assertEqual(titles, SET_ORDER)

    def test_every_photo_once_in_list_order(self):
        if fixtures_on():
            self.skipTest("real data only")
        srcs = [self.home.nodes("img", within=t)[0].attrs["src"] for t in self.tiles()]
        self.assertEqual(srcs, [p["image"].strip() for p in self.items])
        self.assertEqual(len(srcs), 17)

    def test_tiles_link_to_image_and_have_alt(self):
        for t in self.tiles():
            a = self.home.nodes("a", cls="photo-link", within=t)
            self.assertEqual(len(a), 1)
            img = self.home.nodes("img", within=a[0])[0]
            self.assertEqual(a[0].attrs["href"], img.attrs["src"])
            self.assertIn("alt", img.attrs)
            self.assertEqual(img.attrs.get("loading"), "lazy")

    def test_no_empty_caption_parts(self):
        for tag in ("figcaption", "span", "h3"):
            empty = [n for n in self.home.nodes(tag, within=self.section) if not n.text()]
            self.assertEqual(empty, [], f"empty <{tag}>")

    def test_no_carousel_left(self):
        for cls in ("carousel", "slide", "slide-frame"):
            self.assertEqual(self.home.nodes(cls=cls), [], cls)
        scripts = self.home.nodes("script")
        srcs = [s.attrs.get("src", "") for s in scripts]
        self.assertFalse(any("carousel.js" in x for x in srcs), srcs)
        photos_js = [s for s in scripts if "/assets/js/photos.js?v=" in s.attrs.get("src", "")]
        self.assertEqual(len(photos_js), 1, srcs)
        self.assertIn("defer", photos_js[0].attrs)
        self.assertFalse((ROOT / "assets" / "js" / "carousel.js").exists())
        self.assertEqual(len(self.home.nodes("dialog", id="lightbox")), 1)

    def test_no_credit_lines(self):
        self.assertEqual(self.home.nodes(cls="credit-line", within=self.section), [])
        self.assertNotIn("Photo: Austin Lathrop", self.section.text())

    def test_every_set_has_a_blurb_and_story_links_work(self):
        if fixtures_on():
            self.skipTest("real data only")
        heads = self.home.nodes("div", cls="set-head", within=self.section)
        self.assertEqual(len(heads), len(SET_ORDER))
        for h in heads:
            blurb = self.home.nodes("p", cls="set-blurb", within=h)
            self.assertEqual(len(blurb), 1, h.text())
            self.assertGreater(len(blurb[0].text()), 20, h.text())
            for a in self.home.nodes("a", cls="set-story", within=h):
                href = a.attrs["href"]
                if href.startswith("/"):
                    self.assertTrue((site_dir() / href.strip("/") / "index.html").is_file(), href)
        stories = [a.attrs["href"] for a in self.home.nodes("a", cls="set-story", within=self.section)]
        self.assertEqual(stories, ["/stories/beef-prices/", "/stories/plowshare-tea/", "/stories/athens-de-icing/"])

    def test_no_per_photo_pages(self):
        self.assertFalse((site_dir() / "photo").exists())


if __name__ == "__main__":
    unittest.main()
