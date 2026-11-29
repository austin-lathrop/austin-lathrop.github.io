# Photo Carousel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the photo-essay grid and pages with one home-page carousel of 17 captioned images, editable as a list in Pages CMS.

**Architecture:** The images come from a list in `_data/photos.yml`. The Photo section in `index.html` renders it as a CSS scroll-snap strip of `<figure>` slides. A small `assets/js/carousel.js` adds the Previous and Next buttons, arrow keys and the counter. The essays collection, its layout and its form are removed.

**Tech Stack:** Jekyll 3.10 / Liquid 4 (GitHub Pages legacy build), plain CSS/JS, stdlib Python tests, Swift + ImageIO for one-off image prep.

**Spec:** `docs/superpowers/specs/2026-11-29-photo-carousel-design.md`

## Global Constraints

- No Jekyll plugins and no external JS libraries.
- Use the existing palette tokens in `assets/css/site.css`.
- Cache-bust CSS and JS with `?v={{ site.time | date: '%s' }}`.
- Guard blank values with `x and x != ""`.
- Never stage `_drafts/`. Stage explicit paths only.
- Published images carry no EXIF or GPS data.

## Review Focus

1. A list item with a blank `image` must not produce `<img src="">` or an empty slide, and must not count toward "N / total". Test: a fixture item with `image: ""`.
2. A blank caption, credit or link must not produce an empty `<figcaption>`, `<p>` or `<a href="">`. Test: a fixture item with only an image.
3. A link without a scheme gets `https://` through `abs-url.html`. Test: a fixture link `example.com/x`.
4. HTML in a caption is escaped. Test: a fixture caption containing `<b>`.
5. A single photo: buttons and counter hidden and no JS errors. Covered by `carousel.js`, which does nothing when there is one slide. Checked in the browser.

---

### Task 1: Prepare the images

**Files:**
- Create: `assets/images/photos/*.jpg` (16) and `assets/images/photos/mental-health-in-focus.png`, moved from `assets/images/essays/`.
- Test: `tests/test_photos.py::PhotoFilesTest`

- [ ] Write `PhotoFilesTest.test_no_metadata`. For every file in `assets/images/photos`:
  - JPEG: assert there is no APP1 segment, so the bytes contain neither `b"Exif\x00\x00"` nor `b"http://ns.adobe.com/xap"`.
  - PNG: assert there is no `eXIf`, `tEXt`, `iTXt` or `zTXt` chunk.
  - Also assert at least one file exists.
- [ ] Run it: it fails because the folder is missing.
- [ ] Write the scratchpad script `prep.swift`. It reads each file with ImageIO and calls `CGImageSourceCreateThumbnailAtIndex` with `FromImageAlways`, `WithTransform` and `MaxPixelSize` 1600. It writes JPEG at quality 0.85, or PNG, with no properties.
- [ ] Run the script on attachments 3–17 and the NEF, using the filenames in Task 2's data. Run it on the essay PNG too, to strip its metadata.
- [ ] Run the test: it passes. `mdls` shows no latitude.
- [ ] Commit the images and the test.

### Task 2: Carousel on the home page; remove the essays

**Files:**
- Create: `_data/photos.yml`, `assets/js/carousel.js`.
- Modify: `index.html` (Photo section), `_includes/header.html` (nav condition), `_config.yml` (drop the essays collection and default), `sitemap.xml` (drop the essays loop), `assets/css/site.css` (carousel rules; drop rules used only by essay pages).
- Delete: `_essays/`, `_layouts/essay.html`, `assets/images/essays/`, `assets/images/mental-health-in-focus.png`.
- Test: `tests/test_photos.py::CarouselTest`, `tests/test_optional_sections.py`.

**Interfaces:**
- Markup:
  ```
  section#photo > div.carousel[aria-roledescription=carousel][aria-label=Photographs]
    > div.carousel-track[tabindex=0]
      > figure.slide[role=group][aria-roledescription=slide][aria-label="i of N"]
        > div.slide-frame > img
        > figcaption (only if there is a caption, credit or link)
    > div.carousel-controls[hidden]
      > button.prev, p.counter[aria-live=polite], button.next
  ```
- `N` counts only the items with a non-blank image.
- Slide 1's `img` is eager; the rest have `loading="lazy"`.
- `carousel.js` unhides the controls when N > 1 and keeps the counter in sync with the scroll position. Previous/Next scroll by one slide width; ArrowLeft and ArrowRight on the track do the same. With reduced motion, scrolling is instant.

- [ ] Write the `CarouselTest` tests, run on the real build:
  - `test_slide_count_matches_data`: the number of `figure.slide` equals the number of items in `_data/photos.yml` with an image. Read the YAML with the same ruby one-liner as `test_pages_cms.py`, from the fixture file when `FIXTURES=1` and one exists.
  - `test_every_slide_has_src_and_alt`: no `img` has an empty `src` or a missing `alt`.
  - `test_counter_total`: the counter text ends with `/ N`.
  - `test_first_eager_rest_lazy`.
  - `test_no_essay_pages`: there is no `photo/` folder in `_site`.
- [ ] Change `SectionVisibilityTest`: the Photo nav link and `#photo` section must exist exactly when the data has at least one image. The folder check is for Data only.
- [ ] Run the tests: they fail.
- [ ] Implement the files listed above. The captions are in the spec's table, as drafted in `_data/photos.yml`.
- [ ] Build and run the full suite: it passes.
- [ ] Commit.

### Task 3: Pages CMS form, fixtures, guide

**Files:**
- Modify: `.pages.yml` (replace `essays` with `photos`), `tests/test_pages_cms.py`, `README.md`.
- Delete: `tests/fixtures/_essays/`.
- Create: `tests/fixtures/_data/photos.yml` with the following items:
  - a full item;
  - an image-only item;
  - an item with a blank image;
  - an item with a link that has no scheme;
  - an item whose caption contains `<b>`.

- [ ] The `photos` entry:
  - `type: file`, `path: _data/photos.yml`, `format: yaml`, `list: true`.
  - Fields: `image` (image, required, media `images`, path `assets/images/photos`), `alt`, `caption` (text), `credit`, and `link` (pattern `^https?://`).
- [ ] Tests:
  - `test_pages_cms.py`: replace the essays checks with `PHOTO_KEYS = {"image","alt","caption","credit","link"}`, the path `_data/photos.yml`, a required image, and `link` added to the https list.
  - `PopulatedSectionsTest`: replace the essay tests with fixture checks for Review Focus items 1–4.
- [ ] Run the tests: they fail. Implement, then run the full check command; it passes.
- [ ] README: replace "Photo essays" with a "Photo carousel" section that says how to add a photo, write a caption, reorder and remove.
- [ ] Commit.

### Then

- Check in the browser at desktop and phone widths: swiping, buttons, keys, counter, captions, no console errors.
- Run a final review subagent on the whole change, then fix what it finds.
- Push and confirm the live site.
