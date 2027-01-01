# Sinceretoons — site source

Sinceretoons is a 3D animated toon channel about the Sincere family — Marcus, Elena, Eli, and Luna. It publishes short family comedy skits (about 30 seconds each), every one built around a kind point a parent can pass on: noticing the small things, telling the truth, making room for everybody. It is made for parents and families.

**Status: live.** Season 1 — 20 episodes — is published on Instagram, and the full Season 1 compilation is live on YouTube as the channel's front door there. This repository holds the channel's **website**: the front door that introduces the family and gives away the free Family Kindness Sheet.

> **Scope — what this site does:** introduces the family, offers the free Kindness Sheet, takes signups for it (email address, optional first name), and links visitors onward to kindness resources and the channel's socials.
>
> **Scope — what this site does NOT do:** it sells nothing, takes no payments, hosts no videos, and collects nothing beyond the signup fields named above. The episodes live on Instagram and YouTube, not here.

Current source version: **v5.5** (see `CHANGELOG.md`, and `<meta name="build">` in `index.html`). Live: v5.4, deployed from commit `849836c`; v5.5 is not deployed yet.

## The offer — the Family Kindness Sheet

The site's one offer is free: the **Family Kindness Sheet**, a printable with five kindness missions from the episodes, a spot to draw your family doing one kind thing, and a house-rule treaty to fill in together.

- **Plans and prices: none — because** the sheet is a free gift, not a product. There is nothing to buy on this site.
- **How a visitor gets it:** they enter their email (and, if they like, a first name) in the form on the page. The sheet is delivered by email (see Fulfillment below). The sheet itself lives at `assets/kindness-sheet.html`.
- **The gate, stated honestly:** the form is the intended path, but the printable sits at a public, guessable URL on a static host, so anyone who types it can have the sheet without signing up. This is not access control and should not be described as one. See "Open decisions" for the ways to change it.
- **The email delivery's true state:** live and proven once — an on-submit automation sent the delivery email within about a minute on 2026-11-01. One successful send is a smoke test, not a test suite; a repeatable inbox-receipt check is still owed (see Validation).

## What the pipeline does — the visitor flow, end to end

1. The visitor lands on the page: a short branded entrance, the family cast lineup, and each family member's introduction.
2. They read what the Kindness Sheet is ("What's inside") and reach the signup section — "We'll send it ourselves."
3. They submit an email address (required) and a first name (optional).
4. The form's on-submit automation sends the delivery email with the sheet's link, from the family, in the family's voice.
5. The visitor opens the sheet, prints it, and sticks it on the fridge.
6. Onward paths on the same page: the kindness resources shelf (curated family kindness links) and the channel's socials.

## Architecture

A single static site plus its assets. No framework, no build step, no server code in this repo. Styles and scripts live in their own files so that a strict Content-Security-Policy can forbid inline code — the site is still edited and deployed as plain files.

### Main modules — the exact tree inventory

Every file in the repository, and what it is for:

- `README.md` — this file.
- `CHANGELOG.md` — what changed in each version, newest first.
- `LICENSE` — all rights reserved; the printable may be printed and shared on paper.
- `index.html` — the page itself: cast lineup and introductions, the "What's inside" card, the signup section, the resources shelf, and the footer. It carries the page's metadata (Open Graph, canonical, manifest) and one analytics tag.
- `privacy.html` — the privacy note: what the signup collects, who processes it, how to get it deleted, and the children's-data statement.
- `404.html` — the branded not-found page.
- `_headers` — Cloudflare Pages header rules: Content-Security-Policy, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, cache policy. This is the only server-side configuration the site has.
- `robots.txt`, `sitemap.xml` — crawl rules and the two public URLs. The printable is deliberately excluded from both.
- `site.webmanifest` — install metadata and the 192/512 px icons.
- `favicon.ico`, `favicon-32.png`, `favicon-192.png`, `apple-touch-icon.png`, `icon-512.png` — the Eli-face medallion on brand navy with the amber ring.
- `og-image.png` — the 1200×630 share card used by Open Graph and Twitter.
- `package.json`, `.htmlvalidate.json`, `.editorconfig` — tooling only (validation and test commands). The site has no dependencies and no build.
- `scripts/stage-deploy.sh` — builds `dist-site/`, the only folder that is deployed. It excludes `assets/masters/`, tests, CI and tooling.
- `.gitignore` — ignores `node_modules/` and Python caches.
- `.github/workflows/site-checks.yml` — CI: tests, brand spell gate, HTML validation, link checking.
- `tests/test_site.py` — the site's test suite. Dependency-free, runs with `python3`.
- `assets/site.css` — the landing page's styles (the feeling-standard motion layer, responsive rules, reduced-motion support).
- `assets/site.js` — the landing page's behaviour: CTA jump and focus, reading-section default, neighbourhood finder, funnel analytics, scroll-conducted reveals.
- `assets/doc.css` — shared styles for the plain documents (`privacy.html`, `404.html`).
- `assets/kindness-sheet.html` — the Family Kindness Sheet printable (the offer's deliverable). Self-contained on purpose: it is opened from an email link and may be printed or saved away from the site.
- `assets/sheet.js` — the printable's print button.
- `assets/portrait-marcus-176.webp`, `assets/portrait-marcus-320.webp`, `assets/portrait-elena-176.webp`, `assets/portrait-elena-320.webp`, `assets/portrait-eli-176.webp`, `assets/portrait-eli-320.webp`, `assets/portrait-luna-176.webp`, `assets/portrait-luna-320.webp` — the served portraits, at the two widths the layout uses. WebP only: every browser that supports `srcset` ignores `src`, so no JPEG fallback is served.
- `assets/masters/portrait-marcus.png`, `assets/masters/portrait-elena.png`, `assets/masters/portrait-eli.png`, `assets/masters/portrait-luna.png` — the 560×560 source renders. **Never served**: `scripts/stage-deploy.sh` excludes them and the test suite fails if any page references them.
- `scripts/build-images.sh` — rebuilds the served portrait WebPs from the masters (ImageMagick `convert`). Re-running it reproduces the served files byte for byte.

### Why the CSS and JS are separate files

They were inline through v5.3. Splitting them is what allows `_headers` to send a Content-Security-Policy without `unsafe-inline` for scripts, and it means the stylesheet is cached, lintable, and diffable instead of buried in a 27 KB HTML file. It is still a no-build site: edit the file, reload the page.

## Live surfaces

- **Website:** https://sinceretoons.pages.dev — serving v5.4 (deployed from `849836c`). v5.5 is in the repository and awaits deployment (`CHANGELOG.md`).
- **Instagram:** @sinceretoons
- **Threads:** @sinceretoons
- **YouTube:** @sinceretoons (https://www.youtube.com/@sinceretoons)
- Display name on social: **The Sincere Family**

All handles are spelled exactly as the studio's locked brand lexicon records them — and the test suite now enforces that spelling (`tests/test_site.py`, `TestBrandGate`).

## Requirements

- **To view the site:** any modern browser. Nothing to install.
- **To work on the source:** a text editor and any static file server. Python 3 is enough for the tests.
- **Optional, for the validation gate:** Node 20+ (only to run `html-validate`; the site itself needs no Node).

## Local development

```
python3 -m http.server 8000     # or: npm run serve
```

then visit `http://localhost:8000`. Two honest caveats: the embedded signup form is a Google Form iframe (it needs network access to Google to render — the page now shows a plain-link fallback if it does not), and analytics will not fire meaningfully against a local preview because the Umami tag is scoped to `sinceretoons.pages.dev`.

Note that `_headers` is only applied by Cloudflare Pages. A local server will not send the CSP, so a CSP problem shows up at deploy time or in the browser console, not in local preview.

## Tests and gates

The manual gates this project used to rely on (a responsive gate, a brand spell gate, edge verification) are now partly automated, because they leaked: the capture form's own title shipped with the channel name misspelled, and this README's file inventory was already stale one commit later.

```
python3 -m unittest discover -s tests -v   # or: npm test    → the full suite, no dependencies
npm run validate                           # html-validate on all four pages
npm run check                              # both
```

What the suite enforces:

- **Assets** — every local `href`/`src`/`srcset` candidate resolves; no root-absolute local paths (so the site survives being served from a subpath); external links are HTTPS with `rel="noopener"`.
- **Structure** — a viewport meta on every page; no duplicate ids; every id the JavaScript reaches for exists; the Google Form embedded exactly once; the form has a no-JS and a plain-link fallback; images carry `alt` plus `width`/`height`; `<main>` and a skip link exist; Open Graph and canonical metadata present; `og-image.png` really is 1200×630; the manifest, sitemap and robots files are valid and point at pages that exist.
- **Brand gate** — the forbidden misspellings, the required spellings, every `@handle` in prose, and the contact address.
- **CSP compliance** — no inline `<script>`, no inline event handlers, and `_headers` still allows `docs.google.com` (frames) and the analytics host.
- **Weight** — per-image and per-page payload ceilings, so the 1.09 MB portrait problem cannot come back unnoticed.
- **The printable** — carries its own CSS, has a print button, links home, and never uses a root-absolute path (it must work when saved to disk).
- **Documentation drift** — every file in the repository must be named in this README's inventory.

CI runs all of it on every push and pull request, checks local links, and re-checks **external** links weekly (a dead Google Form URL would be invisible otherwise, and it is the site's only conversion path).

## Environment and secrets

**This site has no environment variables and no secrets — because** it is a static page with no server side. Specifically:

- The Umami analytics tag in `index.html` carries a website ID (`3ed5a70b-f989-4bd6-9c07-c1114defee39`). It is a public identifier printed in the served page, not a credential.
- **Credentials for the surrounding systems** (the Cloudflare Pages project, the Google account that owns the form) are held in the studio's secure vault. No keys, tokens, or passwords are stored in this repository, ever.

## Fulfillment — how the Kindness Sheet actually gets delivered

The delivery path, as it works today (email-only; this is the baseline experience):

1. The page embeds a **Google Form** ("Free Family Kindness Sheet" capture form; owner: the studio's Google account). It is embedded exactly once.
2. A bound **Apps Script** project ("Kindness Sheet Delivery") fires on every form submission.
3. It sends the delivery email via GmailApp: **From Sinceretoons <hello@sofritostudio.com>**, subject "Your Family Kindness Sheet is here", body in Marcus and Elena's voice with the sheet's link and the family's sign-off. *Note: that **From** address is a sender description of the live Apps Script, not a contact address; nothing on the served site directs anyone to it. It is flagged for replacement when a dedicated domain inbox exists (the Gmail sender alias moves with it).*
4. **Proven once:** on 2026-11-01 a fresh submission produced the delivery email in the requester's inbox about one minute later, with no human touch.

Known shape limits, stated plainly: the automation sends on every submission (no duplicate-request handling yet, and no unsubscribe handling), and there is no automated bounce detection. A proposed site-mods package (confirmation page with immediate download, a short email copy, duplicate and failure handling, and an inbox-receipt test before the email leg may be called operational) is prepared and **awaits Joshua's approval** — none of it is live.

## Privacy and data

The site collects an email address (and optionally a first name), so it now says so plainly: `privacy.html` states what is collected, that Google processes the form and the delivery email, that Umami counts pages without cookies, that nothing is sold or shared, that deletion happens on request within 30 days, and that the site is written for parents, not children. It is linked twice from the landing page — beside the form and in the footer.

**Privacy contact (interim):** the contact on `privacy.html` is `joshortiz56@gmail.com`, labelled as the Sinceretoons privacy contact. This is an interim personal inbox, owner-controlled, chosen because no dedicated domain inbox exists yet. When a dedicated domain address exists, it replaces this one: update the `mailto:` links in `privacy.html`, the `PRIVACY_CONTACT` value in `tests/test_site.py`, and this paragraph. No Sofrito domain address is used for privacy requests.

The privacy text was written from the facts this repository and its README can actually support. **It has not been reviewed by a lawyer**, and the retention and deletion promises in it (30 days, on request) are commitments the studio must be able to keep operationally before it is treated as final.

## Build and deployment

- **Host:** Cloudflare Pages. **Route:** manual and gated — there is no CI deploy from this repo.
- **What Pages needs:** the staged folder `dist-site/`, which is the repository minus `assets/masters/`, `tests/`, `.github/`, `.git`, `node_modules` and the tooling files. `_headers`, `404.html`, `robots.txt` and `sitemap.xml` are all read from the deploy output; there is nothing to compile.
- **Two ways it happens, both honest:**
  1. **Direct upload from the staged folder:**
     ```
     scripts/stage-deploy.sh                       # builds dist-site/, masters excluded
     npx wrangler pages deploy dist-site --project-name <pages-project>
     ```
     (add `--branch main` for a production deploy; omit it for a preview URL). Never run `wrangler pages deploy .` against the repository root: that would publish `assets/masters/` and the tests.
  2. **Dashboard upload** — upload the staged folder `dist-site/` (see below), never the repository root.
- **A new version is also cut as its own version folder** (`capture-site-v5.5`) in the studio workspace, bundled and fingerprinted (byte size + SHA-256), deployed on Joshua's word, and then **edge-verified** — the live read-back is the verdict, not the upload.
- **Edge verification checklist** (do these against the live URL, not a local preview):
  - `<meta name="build">` reads `v5.5`.
  - The Google Form renders inside its box, and the "open it in a new tab" fallback link is present beneath it.
  - The browser console shows no CSP violations and no 404s.
  - `curl -sI https://sinceretoons.pages.dev/` shows the CSP, `nosniff`, and `Referrer-Policy` headers.
  - One real submission produces one delivery email within about a minute — and only one.
  - The printable opens on a phone and its print button works.
- **Source of truth:** the live build is what sinceretoons.pages.dev serves; this repository mirrors that build's exact source. Pushing here does not deploy anything.

## Validation and known launch requirements

Open items, named honestly (site-relevant only):

- **Profile links:** the channel's Instagram profile links still need Joshua's in-app edit to point at this site and the YouTube channel. The site itself is live; the pointer from the profile is the owed step.
- **Form title spelling:** the capture form's own public title misspells the channel's name (one letter missing). Reported 2026-11-06; the cure is a one-word edit in the form owner's account. The site and the delivery work regardless. This one is outside the repo, which is exactly why the repo's brand gate cannot catch it — it is worth fixing the same week.
- **Delivery upgrade package:** the proposed confirmation/download experience and the email-service decision behind it are open (see Fulfillment). The current email-only delivery stays the baseline until Joshua approves a change.
- **JustServe's `?location=` parameter:** the finder builds `https://www.justserve.org/projects?location=<city>`, which assumes their search reads that parameter server-side. That has not been verified against a real browser. If it does not, the link should stop promising a location-prefilled search and copy the city to the clipboard instead. The label was softened in v5.4 to tell visitors to paste their town if the page does not carry it.
- **A PDF of the sheet:** the printable is an HTML page, which is the weakest format to print from a phone. A pre-rendered `assets/kindness-sheet.pdf` would be more reliable as the emailed deliverable; it does not exist yet.
- **Analytics you don't own:** the Umami script is served from `umami-jet-alpha.vercel.app`, a Vercel deployment the studio does not control. It is allow-listed in the CSP, but if that project is deleted or renamed the subdomain could be reclaimed. Self-hosting it on a domain the studio owns is the durable fix. **Status: deferred** to the cross-venture self-hosting fix; the CSP allow-list stands as built.

## Open decisions

These are product and legal calls, not code defects. Each has been left as-is rather than guessed:

1. **Is the sheet gated or a free download?** *Resolved (owner decision): keep the gate as built — the form stays the advertised path, the printable stays unlinked, and no signed-link build is planned.* It is currently in between: the form is the intended path, but the URL is public and the repo is public. Gating means moving the file to a private bucket behind a signed link; ungating means linking it directly and treating the email as an optional mailing-list opt-in. v5.4 keeps the form as the path and stops advertising the file, which is the smallest honest fix.
2. **Who acts on unsubscribe and deletion requests?** *Resolved (owner decision):* the 30-day deletion and reply-to-unsubscribe promises in `privacy.html` stand. The privacy contact is `joshortiz56@gmail.com`, an interim inbox to be replaced by a dedicated domain address when one exists (see Privacy and data).
3. **Is the LICENSE right?** *Resolved (owner decision): all-rights-reserved with the paper-sharing carve-out as written; no digital redistribution.* It is currently all rights reserved with an explicit carve-out for printing and sharing the sheet on paper. If the studio wants the sheet to be freely redistributable digitally, that paragraph needs changing.

## Security and operational notes

- The page stores nothing: no cookies of its own, no local database, no accounts. Signup data goes to the Google Form and nowhere else.
- External requests the page makes: its own assets, the Umami analytics script, and the embedded Google Form. When a visitor uses the neighbourhood finder, their city text leaves the page in the outbound link they tap — to JustServe or another official search — and never to us.
- The site ships a Content-Security-Policy in `_headers` that forbids inline script, inline event handlers, inline style attributes, framing by other sites, and any external origin other than Google's form and the analytics host. Inline `<style>` is allowed only for the printable, by SHA-256 hash; `'unsafe-inline'` appears nowhere in the policy. A test fails if the printable's CSS changes without its hash being updated.
- Changes to this site follow the studio's web-pages SOP: delta-only builds on the untouched current version, a measured responsive gate, a brand spell gate, and edge verification before a version is called live. The repo-level version of those gates runs in `.github/workflows/site-checks.yml`.

## What is NOT here, and where it lives

- **Episode videos and the Season 1 compilation** — the studio's local workspace storage (video assets are not site source).
- **Render assets** — generation raws, act files, and finishing projects: the same local workspace storage, beside the episodes they belong to. (The four 560×560 portrait masters are mirrored in `assets/masters/` so the served derivatives can be rebuilt.)
- **The signup form and its delivery automation** — the studio's Google account (see Fulfillment).
- **Credentials** — the studio's secure vault (see Environment and secrets).

## Further reading

The project's own governing documents live in the studio workspace, beside this repo's source folder:

- The **web-pages SOP** — how site versions are built, gated, and deployed.
- The **brand lexicon** — the locked spellings of every brand name and handle.
- The **production SOP** and the channel's hook ledger — how episodes are made, gated, and measured.
- The **site-mods package** — the proposed fulfillment upgrade, with its mock-ups and acceptance tests.
