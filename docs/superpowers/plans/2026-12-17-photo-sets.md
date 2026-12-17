# Photo Sets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Photo carousel with photos grouped in titled sets, laid out in uncropped justified rows, with a click-to-enlarge lightbox.

**Architecture:** Liquid groups `site.data.photos` by an optional `set` field and renders one `.photo-set` per set (rows are a wrapping flexbox whose items grow by each photo's width/height ratio `--r`). `assets/js/photos.js` sets `--r` from each loaded image and drives a native `<dialog>` lightbox. The carousel markup, CSS and `carousel.js` go.

**Tech Stack:** Jekyll 3.10 / Liquid 4 (plugin-free, GitHub Pages), plain CSS, plain JS, stdlib-Python tests (`tests/sitelib.py`).

**Spec:** `docs/superpowers/specs/2026-12-17-photo-sets-design.md`

## Global Constraints

- No crop and no background color behind any photo (`background: transparent` / none on every photo wrapper and img).
- Set order = order of each set's first photo in `_data/photos.yml`; photo order within a set = list order; blank `set` → last, heading exactly `More work`.
- Phones: `@media (max-width: 720px)` → one photo per row, full width.
- Blank or whitespace-only `image` items are skipped (keep using `_includes/photo-list.html`).
- Full check: `bundle exec jekyll build -q && python3 -I -m unittest discover -s tests && tests/build_with_fixtures.sh`.
- Commit explicit paths only; never `_drafts/`.

## Review Focus

1. A set with one photo, or a last row with one photo → the photo must not blow up to full width on desktop (row spacer `::after { content: ""; flex: 150 1 0; }` absorbs slack). Checked in the browser in Task 2.
2. Set names differing only by surrounding spaces (`"Design "` vs `"Design"`) → one set (names are `strip`ped). Test in Task 1.
3. A set name with markup (`<b>x</b>`) → escaped in the heading. Test in Task 1 (fixture).
4. JavaScript off → every photo still shows whole (img `object-fit: contain`, transparent) and each tile is a link to the image file. Test in Task 1 (`a.photo-link[href]`).
5. Lightbox at the first/last photo → arrows wrap around; Esc and the close button both close and return focus to the tile. Checked in the browser in Task 2.

---

### Task 1: Sets markup, data and CMS field

**Files:**
- Modify: `index.html` (the `section#photo` block), `_data/photos.yml`, `.pages.yml`, `README.md` (the "Photo carousel" section → "Photos"; menu line label), `tests/fixtures/_data/photos.yml`
- Modify tests: `tests/test_photos.py` (replace `CarouselTest` with `PhotoSetsTest`), `tests/test_optional_sections.py` (fixture tests), `tests/test_pages_cms.py` (`PHOTO_KEYS` adds `"set"`)

**Interfaces:**
- Produces markup used by Task 2: `section#photo > div.photo-set > h3.set-title + div.photo-row > figure.tile[style="--r:1.5"] > a.photo-link[href=<image>] > img[alt][loading=lazy]` then optional `figcaption` (credit `span.credit-line`, `a.project-link`). Photos without a set go in a final `div.photo-set` with `h3.set-title` "More work". Section intro text: `Photojournalism and design. Click a photo to see it larger.`
- Data: each item may have `set:` (string). Values: Cam Ranches ×5; Athens public safety ×2; UGA Miracle Dance Marathon ×3; Plowshare Tea ×3; Athens de-icing (roof-melting-ice, trail-creek); Design (mental-health-in-focus, jaguar-logo).
- Pages CMS: field `set`, label `Set (assignment name)`, type string, description "Photos with the same set name are shown together under that name. Leave blank to put the photo under More work."

- [ ] **Step 1: Write failing tests** in `PhotoSetsTest` (real data, skipped when fixtures on):
  - `test_sets_in_first_appearance_order`: `[h.text() for h3.set-title]` == `["Cam Ranches", "Athens public safety", "UGA Miracle Dance Marathon", "Plowshare Tea", "Athens de-icing", "Design"]`. To get this order, move the two Design items (mental-health-in-focus, then jaguar-logo) to the end of `_data/photos.yml`; every other item keeps its place.
  - `test_every_photo_once_in_list_order`: img srcs across all tiles == data image list (after the reorder), count 17.
  - `test_tiles_link_to_image_and_have_alt`: every `a.photo-link` href == its img src; alt == data alt.
  - `test_no_carousel_left`: no `.carousel`, `.slide`, `.slide-frame` in the page; no `carousel.js`; `/assets/js/photos.js?v=` script present with `defer`; `assets/js/carousel.js` file absent.
  - Fixture tests (`test_optional_sections.py`, fixtures on): fixture items get `set: " <b>Fix</b> "` on the first and `set: "<b>Fix</b>"` on the third, none on jaguar → exactly 2 sets; first heading text `<b>Fix</b>` escaped (raw contains `&lt;b&gt;Fix&lt;/b&gt;`); second heading `More work` holding only jaguar; blank/whitespace images skipped; caption escaped and link gets `https://`; image-only tiles have no figcaption.
  - `test_pages_cms.py`: `PHOTO_KEYS = {"image", "alt", "caption", "credit", "link", "set"}`; label "Photo carousel" → "Photos".
- [ ] **Step 2: Run** the full check. Expected: the new tests FAIL (no `.photo-set`).
- [ ] **Step 3: Implement** the Liquid grouping in `index.html`: collect `set | default: "" | strip` names in first-appearance order with `unless names contains n`; loop names then items whose stripped set equals the name; then items with blank set under "More work" (only if any). Add `set:` values to `_data/photos.yml`, CMS field, README guide text (rename to "Photos", explain Set), fixture `set` values.
- [ ] **Step 4: Run** the full check. Expected: all OK.
- [ ] **Step 5: Commit** `index.html _data/photos.yml .pages.yml README.md tests/...` — "content: photo sets replace the carousel markup".

### Task 2: Rows, lightbox and carousel removal

**Files:**
- Create: `assets/js/photos.js`
- Delete: `assets/js/carousel.js`
- Modify: `assets/css/site.css` (remove `.carousel*`, `.slide*`; add rules below), `index.html` (dialog markup, script tag)

**Interfaces:**
- Consumes Task 1 markup.
- Dialog markup at the end of `section#photo`: `dialog#lightbox[aria-label="Photo viewer"] > button.lb-close[aria-label="Close"] + button.lb-prev[aria-label="Previous photo"] + figure > img + p.lb-count` + `button.lb-next[aria-label="Next photo"]`.
- `photos.js`: on each tile img load (or already `complete`), set the tile's `--r` to `naturalWidth/naturalHeight` (3 decimals). Clicking `a.photo-link` (without modifier keys) → `preventDefault`, open dialog at that tile's index among all tiles; ←/→ and the buttons step with wrap-around; count reads `n / total`; img alt copied from the tile; on close, focus returns to the opening link. Does nothing if `HTMLDialogElement` is missing (links still open the file).

- [ ] **Step 1: CSS** (values decided here):
  - `.photo-set + .photo-set { margin-top: 48px; }` `.set-title` uses the site's small sans label style (`font: 600 var(--t-14)/1.3 var(--sans); letter-spacing: .04em; text-transform: uppercase; color: var(--ink-2); margin: 0 0 12px;`).
  - `.photo-row { display: flex; flex-wrap: wrap; gap: 12px; }` `.photo-row::after { content: ""; flex: 150 1 0; }`
  - `.tile { --r: 1.5; flex: calc(var(--r) * 100) 1 calc(var(--r) * 240px); margin: 0; }` `.tile img { display: block; width: 100%; aspect-ratio: var(--r); height: auto; object-fit: contain; background: transparent; }`
  - `@media (max-width: 720px) { .tile { flex-basis: 100%; } .photo-row::after { display: none; } }`
  - Dialog: full-viewport, `background: rgba(10,14,12,.94)`, img `max-width: 92vw; max-height: 84vh; object-fit: contain`, round 44px white-outlined buttons matching the old carousel buttons.
- [ ] **Step 2: Write `photos.js`** per the Interfaces block; script tag `/assets/js/photos.js?v={{ site.time | date: '%s' }}` with `defer`; delete `carousel.js`.
- [ ] **Step 3: Run** the full check. Expected: all OK.
- [ ] **Step 4: Browser check** (local server on `_site`): desktop — rows line up with equal heights per row, no green anywhere (`getComputedStyle` background of every `.tile`, `.tile img` is transparent), a lone last photo not wider than ~1.6× target; lightbox opens, arrows/keys wrap 17→1, Esc closes and focus returns. Phone (375px) — one per row, no horizontal overflow.
- [ ] **Step 5: Commit** `assets/js/photos.js assets/js/carousel.js assets/css/site.css index.html` — "style: justified photo rows and lightbox".

### Task 3: Review and publish

- [ ] Final reviewer subagent (opus) on the diff since `3b1ca70`; fix findings; full check.
- [ ] Mark the carousel spec superseded (one line at its top pointing to this spec).
- [ ] Push to main; confirm Pages build `built <sha>`; live check: 6 set headings, 17 tiles, `photos.js` 200, `carousel.js` 404.
