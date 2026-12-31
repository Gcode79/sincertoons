# Changelog — Sinceretoons site

Versions are the studio's build folders (`capture-site-vX.Y`). Every entry names
what changed in the served source, so a live page can be matched to a commit.

## v5.4 — 2026-12-31

Review pass: correctness, accessibility, weight, and the gates that were meant
to catch these things by hand.

### The offer and the form
- The Google Form is now embedded **once**. The duplicate copy inside the
  pop-out card was removed, along with the card itself: two live copies of the
  form meant two payload loads and a real chance of double-delivering the sheet
  to one person (the delivery automation sends on every submission).
- The hero button is now a plain anchor to `#signup` instead of a modal trigger,
  so the page's one action works with JavaScript disabled.
- Added a visible "open it in a new tab" link, a mailto fallback, and a
  `<noscript>` block under the form. Previously, if Google was blocked, the
  single conversion path failed silently and completely.
- Added `<link rel="preconnect">` for `docs.google.com`.

### Privacy and legal
- New `privacy.html`: what is collected (email, optional first name), who
  processes it (Google, Umami, Cloudflare), what is never done (selling,
  ad-tracking), retention and deletion within 30 days, unsubscribe route, and a
  children's-data statement. Linked from the form area and the footer.
- The printable is no longer linked from the landing page, so the signup is not
  bypassed by a visible link. Its URL remains public — see "Open decisions".

### Accessibility
- The family lineup is a real `<ul>` with a visually hidden heading; the
  invalid `aria-label` on a `<div>` is gone.
- "We'll send it ourselves" is a real `<h2>`.
- Added `<main>` and a skip link.
- The finder's hint and results are `role="status"` and are announced; they are
  toggled by class, not inline style.
- Removed the un-focusable "modal" rather than shipping a dialog with no focus
  trap and no scroll lock.

### Performance
- Portraits: 1.09 MB of 560×560 PNGs → 51 KB of WebP (`176w`/`320w` via
  `srcset`) with 53 KB of JPEG fallback. Masters moved to `assets/masters/` and
  are never served.
- All images carry `width`/`height` and `decoding="async"`.

### SEO and sharing
- Open Graph and Twitter card metadata, canonical URL, and a 1200×630
  `og-image.png` so links shared from Instagram and YouTube render properly.
- `site.webmanifest` (with the new 512 px icon), `robots.txt`, `sitemap.xml`,
  and a branded `404.html`.

### Security
- New `_headers` (Cloudflare Pages): Content-Security-Policy, `nosniff`,
  `Referrer-Policy`, `Permissions-Policy`, cache policy, and `noindex` on the
  printable.
- To allow a CSP without `unsafe-inline` for scripts, the inline `<style>` and
  both inline `<script>` blocks were extracted to `assets/site.css`,
  `assets/site.js` and `assets/sheet.js`.

### Measurement
- Funnel events for the CTA, the neighbourhood search, form-fallback opens,
  mailto clicks, and outbound clicks. Previously the site had analytics and
  measured nothing that mattered.
- Umami is scoped with `data-domains="sinceretoons.pages.dev"`.

### Documentation and developer experience
- `tests/test_site.py` — 31 dependency-free tests: missing assets, stale ids,
  duplicate ids, viewport, landmarks, single form embed, brand spell gate, CSP
  compliance, payload budget, printable self-containment, sitemap/manifest
  validity, and README inventory drift.
- `.github/workflows/site-checks.yml` — those tests, HTML validation, and link
  checking (local on push, external weekly).
- `README.md` rewritten: accurate file inventory, deploy runbook, and a section
  of open decisions instead of silent guesses. `package.json` (tooling only),
  `.htmlvalidate.json`, `.editorconfig`, `.gitignore`, `LICENSE`, this file.
- `<meta name="build" content="v5.4">` so a deployed page can be identified.
- `assets/kindness-sheet.html`: viewport meta (it rendered unreadable on phones,
  which is where email links are opened), a print button with a keyboard
  fallback, `@page` no longer forces US Letter, print-clean rules, and real
  links back to the site instead of plain text.

## v5.3 — 2026-11-02 (baseline, previously described in README)

- Capture site with the embedded Google Form, cast lineup, "What's inside" card,
  resources shelf, JustServe finder, Umami analytics, and the motion layer.
- Favicons added in commit `91d93cb` (not reflected in the README before v5.4).
