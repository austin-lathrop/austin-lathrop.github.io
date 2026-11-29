# Data Section Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a Data section, built like Photo, where each chart has its own page showing the owner's Datawrapper or Flourish chart live and interactive.

**Architecture:** A new `charts` collection (`_charts/`, permalink `/data/:slug/`) with a `chart` layout. An include `chart-embed.html` outputs pasted embed code verbatim, or turns a share link into an iframe. The home page and header show the section only when charts exist. `.pages.yml` gains a Charts form.

**Tech Stack:** Jekyll 3.10 (GitHub Pages, no plugins), Liquid, existing stdlib test harness (`tests/sitelib.py`, `tests/build_with_fixtures.sh`).

**Spec:** `docs/superpowers/specs/2026-11-29-data-section-design.md`. Context: `docs/superpowers/specs/2026-11-03-journalism-portfolio-design.md`.

## Global Constraints

- The owner edits only through Pages CMS. Every chart field is a form field.
- Blank optional fields remove their element. No `src=""`, no `href=""`, no empty `<dd>`.
- Embed code is output unescaped and unmodified (`{{ page.embed }}`): the owner is the only editor.
- No Jekyll plugins. Must build on GitHub Pages' Jekyll 3.10.
- `_drafts/` (the owner's unpublished story) is never staged: stage explicit paths, never `git add -A`.
- Copy is sentence case. No all-caps labels.

## Review Focus

1. **Datawrapper embed code** pasted whole (iframe plus resize `<script>`) must render the chart and keep its auto-height script. Test: `test_raw_embed_output_verbatim`.
2. **A plain share link instead of code** (Datawrapper `datawrapper.dwcdn.net/<id>/<n>/`, Flourish `public.flourish.studio/visualisation/<id>/`) must become a working iframe. Tests: `test_datawrapper_link_becomes_iframe`, `test_flourish_link_becomes_embed_iframe`.
3. **No preview image** must give a text tile, never an empty image. Test: `test_tile_without_preview_has_no_img`.
4. **Content-driven section visibility**, now that the owner has a photo essay. The launch-state test must follow the actual collections, not assume they're empty. Test: `test_nav_matches_content`.
5. **Undated or partly filled charts** must leave no empty facts. Test: `test_blank_chart_fields_leave_no_empty_elements`.

---

### Task 1: Chart pages and embed handling

**Files:**
- Create: `_layouts/chart.html`, `_includes/chart-embed.html`, `tests/test_charts.py`, `tests/fixtures/_charts/2026-01-01-raw-code.md`, `tests/fixtures/_charts/2026-01-02-dw-link.md`, `tests/fixtures/_charts/2026-01-03-flourish-link.md`, `tests/fixtures/_charts/2026-01-04-bare.md`
- Modify: `_config.yml` (add the collection `charts: {output: true, permalink: /data/:slug/}` and a `layout: chart` default for type `charts`), `assets/css/site.css`

**Interfaces:**
- Produces chart front matter: `title`, `dek`, `embed` (code or link), `preview`, `preview_alt`, `tool`, `data_source`, `made` (YYYY-MM-DD; display "%B %Y"), `notes`.
- Produces `{% include chart-embed.html code=<string> title=<string> %}`:
  - stripped code starting with `<` → output verbatim;
  - contains `public.flourish.studio/visualisation/<id>` → `<iframe src="https://flo.uri.sh/visualisation/<id>/embed">`;
  - any other link → `<iframe src=<abs-url>>` at height 600, plus the Datawrapper resize listener when the host is `datawrapper.dwcdn.net`.

- [ ] **Step 1: Write failing tests** in `tests/test_charts.py`, fixture-only (skipped without `FIXTURES=1`):
  - `test_raw_embed_output_verbatim`: `/data/raw-code/` contains the fixture's exact `<iframe … src="https://datawrapper.dwcdn.net/TEST1/2/" …>` and its `datawrapper-height` script text.
  - `test_datawrapper_link_becomes_iframe`: `/data/dw-link/` has an `iframe` with src `https://datawrapper.dwcdn.net/TEST2/1/` and page text containing `datawrapper-height`.
  - `test_flourish_link_becomes_embed_iframe`: `/data/flourish-link/` has an `iframe` with src `https://flo.uri.sh/visualisation/123456/embed`.
  - `test_chart_facts`: raw-code shows "Made with" Datawrapper, "Data" fixture source, and date "January 2026".
  - `test_blank_chart_fields_leave_no_empty_elements`: on `/data/bare/` (title + embed only), no empty `dd`/`p`/`h2`; no "Made with", "Data" or "Date" labels.
  - `test_next_chart_link`: `/data/bare/` "Next chart" points to `/data/flourish-link/` (newest-created first, wrapping).
- [ ] **Step 2:** Run `tests/build_with_fixtures.sh`. Expected: the new tests FAIL (no pages).
- [ ] **Step 3: Implement** the include and the layout. Model the layout on `_layouts/essay.html` (head with title and dek, `.facts` list, full-width `.chart-frame` holding the embed, closing "About this chart" plus "Next chart", contact band). Order: `site.charts | reverse` (filenames start with the creation date). CSS: `.chart-frame { margin: 0 0 48px; }`, iframes `width: 100%`, and no fixed height for raw code.
- [ ] **Step 4:** Run both suites. Expected: PASS.
- [ ] **Step 5: Commit** the listed files: `feat: chart pages with live embeds`.

### Task 2: Data section on the home page, nav, sitemap

**Files:**
- Modify: `index.html` (Data section after Photo), `_includes/header.html` (Data link), `sitemap.xml` (chart URLs), `_layouts/default.html` (`og_image` falls back to `page.preview`), `tests/test_optional_sections.py`, `tests/test_search.py`

**Interfaces:** consumes the Task 1 front matter and URLs.

- [ ] **Step 1: Write failing tests:**
  - Replace `test_sections_hidden_at_launch` with `test_nav_matches_content`: nav includes "Photo" iff `_essays/` has files, and "Data" iff `_charts/` has files (count files under ROOT). The `#photo` and `#data` sections are present exactly when their nav links are.
  - `test_data_grid_tiles` (fixtures): `#data` links to all four fixture charts, newest first.
  - `test_tile_without_preview_has_no_img` (fixtures): the bare tile has no `img` and has class `no-preview`.
  - `test_sitemap_lists_charts` (fixtures): sitemap contains `https://austin-lathrop.github.io/data/raw-code/`.
- [ ] **Step 2:** Run both suites. Expected: the new tests FAIL.
- [ ] **Step 3: Implement.**
  - Home section copy: heading "Data", blurb "Charts and maps. Each opens live, so you can explore the data."
  - Tile: preview `img` with `object-fit: contain` on `var(--box)` (3:2), title `h3`, line "{tool}, data from {data_source}" built only from the present parts.
  - With no preview, a bordered `.no-preview` box holding the title.
  - Nav: a "Data" link after "Photo" when `site.charts.size > 0`.
- [ ] **Step 4:** Run both suites. Expected: PASS.
- [ ] **Step 5: Commit**: `feat: Data section on the home page`.

### Task 3: Pages CMS Charts form

**Files:** Modify `.pages.yml`, `tests/test_pages_cms.py`, `README.md`.

- [ ] **Step 1: Failing test** `test_chart_form`: the entry `charts` has path `_charts`, filename `"{year}-{month}-{day}-{primary}.md"`, and field names exactly `{title, dek, embed, preview, preview_alt, tool, data_source, made, notes}`. `title` and `embed` are required. `embed` type is `code` or `text`.
- [ ] **Step 2:** Run. Expected: FAIL.
- [ ] **Step 3: Implement** with plain labels:
  - "Embed code or share link", with help: "In Datawrapper: Publish → Embed. In Flourish: Export & publish → Embed. Paste all of it."
  - "Preview image for the home page"
  - "Made with"
  - "Data source"
  - "Date made"
  - "About this chart"

  Add a "Add a chart" section to `README.md`.
- [ ] **Step 4:** Run. Expected: PASS. **Commit**: `feat: Charts form in Pages CMS`.

### Task 4: First real chart (Oglethorpe PFAS map)

**Files:** Create `_charts/2026-11-29-pfas-testing-georgia.md` and `assets/images/charts/pfas-testing-georgia.png`.

- [ ] **Step 1:** Front matter:
  - `title: "Oglethorpe plus 30 other Georgia counties not tested for PFAS"`
  - `tool: Datawrapper`
  - `embed`: the owner's code verbatim, as a YAML block scalar.
  - `dek`: Claude's one-line draft for the owner to edit.
  - `data_source`, `made`, `notes`: blank until the owner says.
- [ ] **Step 2:** Make the preview image from the published chart: try `https://datawrapper.dwcdn.net/ZTbwv/full.png`, else screenshot it at 1200px wide with a headless browser. Check it has no EXIF.
- [ ] **Step 3:** Build and run both suites (PASS). Load `/data/pfas-testing-georgia/` in the browser at 1280 and 375. The map must render and resize itself to full height.
- [ ] **Step 4: Commit and push.** Wait for the Pages build. Check the live page and home tile return 200, and the map renders on the live site.
