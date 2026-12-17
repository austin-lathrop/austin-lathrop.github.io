import json
import subprocess
import unittest

from sitelib import ROOT, fixtures_on, site_dir

PROFILE_KEYS = {"name", "opening_line", "availability", "email", "linkedin", "portrait", "portrait_alt", "cv",
                "contact_heading", "outlets", "about", "skills"}
STORY_KEYS = {"headline", "dek", "outlet", "date", "original_url", "lead", "image", "lead_embed", "image_alt", "image_caption",
              "image_credit", "photos", "body"}
STORY_PHOTO_KEYS = {"image", "embed", "alt", "caption", "credit", "after_paragraph"}
PHOTO_KEYS = {"image", "alt", "caption", "link", "set"}
PHOTO_SET_KEYS = {"name", "blurb", "story"}
VIDEO_KEYS = {"title", "outlet", "year", "runtime", "role", "url", "lead"}


def load_config():
    out = subprocess.run(
        ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.dump(YAML.load_file(ARGV[0]))", str(ROOT / ".pages.yml")],
        capture_output=True, text=True, check=True,
    )
    return json.loads(out.stdout)


def entry(cfg, name):
    found = [c for c in cfg["content"] if c["name"] == name]
    assert len(found) == 1, f"no content entry {name!r}"
    return found[0]


def names(fields):
    return {f["name"] for f in fields}


def subfields(fields, name):
    return [f for f in fields if f["name"] == name][0]["fields"]


class PagesCmsConfigTest(unittest.TestCase):
    def setUp(self):
        self.cfg = load_config()

    def test_all_template_fields_editable(self):
        self.assertEqual(names(entry(self.cfg, "profile")["fields"]), PROFILE_KEYS)
        stories = entry(self.cfg, "stories")["fields"]
        self.assertEqual(names(stories), STORY_KEYS)
        self.assertEqual(names(subfields(stories, "photos")), STORY_PHOTO_KEYS)
        photos = entry(self.cfg, "photos")
        self.assertTrue(photos.get("list"))
        self.assertEqual(names(photos["fields"]), PHOTO_KEYS)
        sets = entry(self.cfg, "photo_sets")
        self.assertTrue(sets.get("list"))
        self.assertEqual(sets["path"], "_data/photo_sets.yml")
        self.assertEqual(names(sets["fields"]), PHOTO_SET_KEYS)
        videos = entry(self.cfg, "videos")
        self.assertTrue(videos.get("list"))
        self.assertEqual(names(videos["fields"]), VIDEO_KEYS)

    def test_paths_match_site(self):
        self.assertEqual(entry(self.cfg, "profile")["path"], "_data/profile.yml")
        self.assertEqual(entry(self.cfg, "videos")["path"], "_data/videos.yml")
        self.assertEqual(entry(self.cfg, "stories")["path"], "_stories")
        self.assertEqual(entry(self.cfg, "photos")["path"], "_data/photos.yml")
        self.assertEqual([c for c in self.cfg["content"] if c["name"] == "essays"], [])

    def test_media_config(self):
        media = {m["name"]: m for m in self.cfg["media"]}
        images = media["images"]
        self.assertEqual((images["input"], images["output"]), ("assets/images", "/assets/images"))
        self.assertEqual(images["rename"], "safe")
        self.assertTrue({"jpg", "jpeg", "png", "webp"} <= set(images["extensions"]))
        files = media["files"]
        self.assertEqual((files["input"], files["output"]), ("assets/files", "/assets/files"))
        self.assertEqual(files["rename"], "safe")
        self.assertIn("pdf", files["extensions"])

    def test_story_filename_pattern(self):
        self.assertEqual(entry(self.cfg, "stories")["filename"], "{year}-{month}-{day}-{primary}.md")

    def test_required_story_fields(self):
        req = {f["name"] for f in entry(self.cfg, "stories")["fields"] if f.get("required")}
        self.assertEqual(req, {"headline", "outlet", "date", "original_url"})

    def test_carousel_photos_upload_to_their_folder(self):
        photos = entry(self.cfg, "photos")
        self.assertEqual(photos["label"], "Photos")
        img = [f for f in photos["fields"] if f["name"] == "image"][0]
        self.assertEqual(img["options"], {"media": "images", "path": "assets/images/photos"})
        st = [f for f in photos["fields"] if f["name"] == "set"][0]
        self.assertEqual(st["type"], "string")


    def test_link_fields_require_https(self):
        pairs = [("stories", None, "original_url"), ("photos", None, "link"),
                 ("profile", None, "linkedin"), ("videos", None, "url")]
        for entry_name, _, field in pairs:
            f = [x for x in entry(self.cfg, entry_name)["fields"] if x["name"] == field][0]
            self.assertEqual(f.get("pattern", {}).get("regex"), "^https?://", f"{entry_name}.{field}")

    def test_photo_rows_need_an_image_and_number_starts_at_one(self):
        photos = subfields(entry(self.cfg, "stories")["fields"], "photos")
        img = [f for f in photos if f["name"] == "image"][0]
        self.assertFalse(img.get("required"), "a chart row has no image")
        num = [f for f in photos if f["name"] == "after_paragraph"][0]
        self.assertEqual(num["options"]["min"], 1)
        carousel = entry(self.cfg, "photos")["fields"]
        self.assertTrue([f for f in carousel if f["name"] == "image"][0].get("required"))


    def test_chart_form(self):
        charts = entry(self.cfg, "charts")
        self.assertEqual(charts["path"], "_charts")
        self.assertEqual(charts["filename"], "{year}-{month}-{day}-{primary}.md")
        self.assertEqual(names(charts["fields"]),
                         {"title", "dek", "embed", "preview", "preview_alt", "tool", "data_source", "made", "notes"})
        req = {f["name"] for f in charts["fields"] if f.get("required")}
        self.assertEqual(req, {"title", "embed"})
        embed = [f for f in charts["fields"] if f["name"] == "embed"][0]
        self.assertIn(embed["type"], ("code", "text"))


@unittest.skipUnless(fixtures_on(), "needs tests/build_with_fixtures.sh")
class CmsEdgeCasesTest(unittest.TestCase):
    def test_future_dated_story_still_published(self):
        self.assertTrue((site_dir() / "stories" / "future-dated" / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
