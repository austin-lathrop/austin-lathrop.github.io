# Photo section: sets by assignment (replaces the carousel)

Short design. Approved in chat on 2026-12-17 ("Sets by assignment").

## Why

The Photo section is there to show an editor that Austin can shoot (and design). The carousel
(spec `2026-11-29-photo-carousel-design.md`) put every photo in one fixed-size frame with a pale
green background. Of the 17 photos, 10 are horizontal and 7 are vertical, so the frame either shows
green bars beside a photo or would have to crop it. Austin called it "half baked".

## Goals

- Every photo shows whole: no crop, no background box, no bars.
- Photos are grouped in sets by assignment, each with a small heading. Since there are no captions
  for now, the set name gives the photos their context.
- Within a set, photos sit in rows that keep their real shapes; each row's photos share one height
  and fill the row edge to edge (justified rows).
- Clicking a photo opens it large on a dark screen, with previous/next arrows (keys too) and Esc to
  close. Stepping goes through all photos in page order, across sets.
- Phones (max-width 720px): one photo per row, full width.
- Pages CMS: each photo gets a **Set** field so new photos can be grouped from the editor.

## Non-goals and anti-goals

- No cropping to a uniform grid; no captions (dropped earlier, fields stay); no per-photo pages.
- Anti-goal: anything that again leaves a colored box around a photo.

## Approaches

1. **Justified rows per set (picked).** Each photo is a flex item whose grow and base width follow
   its width/height ratio, so a row lines up at one height without cropping. Needs each photo's
   ratio: a small script reads it from the loaded image; until then a 3:2 guess is used, and without
   the script the rows still work, just with that guess and `object-fit: contain` on a transparent
   background (no box color).
2. **Masonry columns** (CSS columns). No script, but reading order runs down columns, sets with 2–3
   photos look ragged, and the lightbox order no longer matches what the eye reads.
3. **Uniform square grid.** Tidiest, but crops every photo — rejected by the "show whole" goal.

## Decided

- Data: optional `set` field per item in `_data/photos.yml`. Sets appear in the order of their
  first photo in the list; photos keep their list order within a set. Photos with a blank set go
  last under the heading "More work".
- Set names (my calls, renamable in Pages CMS): Cam Ranches; Athens public safety; UGA Miracle
  Dance Marathon; Plowshare Tea; Athens de-icing (Trail Creek, melting roof ice); Design (Mental
  Health in Focus, Jaguar logo).
- Credit and "See the full project" link stay, shown small under the photo when present.
- The lightbox is a native `<dialog>`; the photo's alt text is its accessible name. The carousel's
  markup, CSS and `carousel.js` are removed; a new `photos.js` handles row ratios and the lightbox.
- Blank or whitespace image paths are still skipped (`photo-list.html`).

## Left to the builder

Row target height (about 260px desktop), gaps, heading style (reuse the site's small sans label
style), and exact lightbox chrome.

## Built differently from the plan

Plain CSS flex rows left a lone last photo (Cam Ranches has five horizontal photos) much larger than
the rest. `photos.js` instead splits each set into rows with a small dynamic-programming pass: every
row fills the width, rows stay as close as possible to 300px tall, and no row grows past 480px (a
capped row's last photo is padded so the next row can't slide up). The CSS flex rows remain the
fallback without JavaScript, and phones (max-width 720px) stack one photo per row.
