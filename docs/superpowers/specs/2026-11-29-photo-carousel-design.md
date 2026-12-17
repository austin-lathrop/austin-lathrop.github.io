> **Superseded** on 2026-12-17 by `2026-12-17-photo-sets-design.md` (photo sets replace the carousel).

# Photo carousel: design (short)

Date: 2026-11-29
Status: approved by owner ("Yes, build it")

## Why

The owner wants editors to see their photography at a glance on the home page, without opening a separate page per photo essay. The photos sit next to Writing and Data as proof of a third skill.

## What gets built

- **Home page Photo section becomes one carousel.** It shows one photo at a time, fitted whole and never cropped, with its caption and credit below. Visitors move through it by swiping on phones, with Previous/Next buttons and keyboard arrows on a computer, and a "4 / 17" counter shows where they are. Nothing auto-plays.
- **Photo essay pages go away**, along with the `_essays` collection, `_layouts/essay.html`, the essays entry in the sitemap and the "Photo essays" form. The chart page keeps the styles it shares with the old essay page.
- **Data lives in `_data/photos.yml`**, a list. Each item has `image` (required), `alt`, `caption`, `credit` and `link` (optional, https). A slide with a link shows "See the full project".
- **Pages CMS "Photo carousel"** replaces "Photo essays". It's one list where the owner adds, edits and drags photos into order. Images upload to `assets/images/photos`.
- **The Photo section and its menu link show only when the list has at least one photo with an image.**

## Approaches

- **A, chosen: built in, no library.** A CSS scroll-snap strip (swipe works natively) plus a small script for buttons, keys and the counter. Without the script, it is still a swipeable strip.
- B: a carousel library from a CDN. Rejected: extra outside code for transitions the owner didn't ask for.
- C: an auto-playing slideshow. Rejected: an editor can't stop to study a photo, and it's harder to use with screen readers.

## The 17 images (owner's order)

1. Mental Health In Focus (the current essay image, a page design). Links to the Drive file.
2. Five CAM Ranches photos, Sept. 24, 2026.
3. Two public safety presentation photos, Sept. 23, 2025.
4. The Jaguar logo, captioned "Logo design."
5. Three UGA Miracle Dance Marathon photos, March 29, 2025.
6. Three Plowshare tea night photos, Nov. 9, 2026.
7. The roof drip photo, Jan. 27, 2026.
8. Trail Creek, Feb. 17, 2026, converted from the RAW .NEF.

## Claude's calls (correctable)

- **Source images:** the chat attachments, plus the NEF converted from the original.
  - Every file is re-encoded with all metadata dropped (the iPhone originals carry GPS), applying rotation first.
  - The long edge is capped at 1600px. Photos are saved as JPEG; the Mental Health page design stays PNG because it has small text.
- **Captions:** AP style, from facts in the owner's published stories (beef, Plowshare, de-icing) or visible in the photo. Unknown names are left out.
- **Credits:** "Photo: Austin Lathrop" on photos, "Design: Austin Lathrop" on the page design and the logo.
- **Frame size:** at most 680px tall on a computer, and square on phones (half the set is landscape). Photos that don't fit those proportions get light gray bars at the sides or top.
- **The old address `/photo/mental-health-in-focus/` stops working.** The site is days old, so there is no redirect.

## Non-goals

Auto-play, thumbnails strip, full-screen view, and separate carousels per shoot.

## Done when

- The carousel shows all 17 with captions, swipes on a phone, and works by buttons and keys on a computer.
- No published photo carries location or camera metadata.
- Tests cover: the slide count matches the data, blank optional fields leave no empty elements, a photo without an image is skipped, the Pages CMS form matches the template, and the images carry no metadata.
