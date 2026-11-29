# Data section: design (short)

Date: 2026-11-29
Status: built and live 2026-11-29 (owner gave the go-ahead by sending chart embeds)

## Why

The charts prove the owner can make data visualizations, a hiring signal for editors next to writing and photography. They are standalone pieces: none needs to point to a story, and some are unpublished.

## What gets built

A **Data** section that works like the Photo section, but each chart's page shows the chart live and interactive.

- **Home page:** a "Data" section after Photo, plus a "Data" link in the top menu. Both appear only once at least one chart exists. It is a grid of tiles, each showing a preview image, the title and a short line (tool and data source). A tile opens the chart's page.
- **Chart page** (`/data/<name>/`):
  - Title and one-line summary.
  - A facts column: Made with, Data, Date.
  - The **live chart** at full page width.
  - An optional "About this chart" note.
  - A "Next chart" link and the email / CV band, the same as on photo essay pages.
- **Pages CMS "Charts" form:**
  - Title (required).
  - Summary.
  - **Embed code** (required): paste the code Datawrapper or Flourish gives you. A plain share link also works.
  - Preview image (for the home tile) and its description.
  - Made with.
  - Data source.
  - Date.
  - About this chart.

## Approaches considered

- **A, chosen by owner:** a grid like the Photo section, with tiles opening a page per chart where it is interactive. This keeps the home page fast, and each chart gets room and its own link to send an editor.
- B: every chart live on the home page. Rejected: slow on phones, and charts get cramped.
- C: charts inside the Photo section. Rejected: it hides the data skill among photo essays.

## Decisions (owner's)

- The charts are standalone: no story links.
- The owner pastes embed code directly, and the site shows it as-is so the chart stays fully interactive.

## Decisions (Claude's calls, correctable)

- **Plain share links work too.** A Datawrapper link (`datawrapper.dwcdn.net/...`) or a Flourish link (`public.flourish.studio/visualisation/...`) becomes the right interactive frame automatically. Anything starting with `<` is treated as embed code.
- **Preview images are fitted whole** inside the tile (letterboxed on the light background), not cropped, so axes and labels aren't cut off. With no preview image, the tile shows the title alone in a bordered box. It never shows an empty image.
- **Charts are listed in the sitemap and get social preview cards**, because unlike stories they are the owner's original work.
- **Order:** newest date first. Charts without a date come after, in the order they were added.
- **Containment:** broken embed code only affects that chart's page; the build and every other page stay fine. Script tags in the code are allowed because the owner is the only editor.

## Non-goals

- Automatic preview images taken from Datawrapper or Flourish.
- Story links.
- Editing charts inside the site.
- Charts inside story pages. That could come later.

## Done when

- A chart added through Pages CMS shows on the home grid and opens a working interactive page, on desktop and phone.
- The section and menu link stay hidden with no charts.
- Tests cover embed code, share links, a missing preview image, blank optional fields and section hiding.
