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
    """The carousel list the build used: the fixture copy when fixtures are on and it exists."""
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
        self.assertTrue(files, "no carousel images")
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


class CarouselTest(unittest.TestCase):
    def setUp(self):
        self.home = load("index.html")
        self.items = with_image(photo_data())
        if not self.items:
            self.skipTest("no photos")
        self.section = self.home.nodes("section", id="photo")[0]

    def slides(self):
        return self.home.nodes("figure", cls="slide", within=self.section)

    def test_slide_count_matches_data(self):
        self.assertEqual(len(self.slides()), len(self.items))
        labels = [s.attrs.get("aria-label") for s in self.slides()]
        n = len(self.items)
        self.assertEqual(labels, [f"{i} of {n}" for i in range(1, n + 1)])

    def test_every_slide_has_src_and_alt(self):
        for img in self.home.nodes("img", within=self.section):
            self.assertTrue(img.attrs.get("src"), img.attrs)
            self.assertIn("alt", img.attrs)

    def test_counter_total(self):
        counter = self.home.nodes("p", cls="counter", within=self.section)[0]
        self.assertEqual(self.home.nodes("span", cls="now", within=counter)[0].text(), "1")
        self.assertEqual(self.home.nodes("span", cls="total", within=counter)[0].text(), str(len(self.items)))

    def test_first_eager_rest_lazy(self):
        imgs = self.home.nodes("img", within=self.section)
        self.assertNotEqual(imgs[0].attrs.get("loading"), "lazy")
        self.assertTrue(all(i.attrs.get("loading") == "lazy" for i in imgs[1:]))

    def test_no_empty_caption_parts(self):
        for tag in ("figcaption", "p", "a", "span"):
            empty = [n for n in self.home.nodes(tag, within=self.section) if not n.text() and tag != "a"]
            self.assertEqual(empty, [], f"empty <{tag}>")
        for a in self.home.nodes("a", within=self.section):
            self.assertTrue(a.attrs.get("href"), a.attrs)

    def test_script_loaded(self):
        srcs = [s.attrs.get("src", "") for s in self.home.nodes("script")]
        self.assertTrue(any("/assets/js/carousel.js?v=" in s for s in srcs), srcs)

    def test_no_essay_pages(self):
        self.assertFalse((site_dir() / "photo").exists())


if __name__ == "__main__":
    unittest.main()
