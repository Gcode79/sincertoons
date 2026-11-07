# Sinceretoons — site source

Sinceretoons is a 3D animated toon channel about the Sincere family — Marcus, Elena, Eli, and Luna. It publishes short family comedy skits (about 30 seconds each), every one built around a kind point a parent can pass on: noticing the small things, telling the truth, making room for everybody. It is made for parents and families.

**Status: live.** Season 1 — 20 episodes — is published on Instagram, and the full Season 1 compilation is live on YouTube as the channel's front door there. This repository holds the channel's **website**: the front door that introduces the family and gives away the free Family Kindness Sheet.

> **Scope — what this site does:** introduces the family, offers the free Kindness Sheet, takes signups for it (email address, optional first name), and links visitors onward to kindness resources and the channel's socials.
>
> **Scope — what this site does NOT do:** it sells nothing, takes no payments, hosts no videos, and collects nothing beyond the signup fields named above. The episodes live on Instagram and YouTube, not here.

## The offer — the Family Kindness Sheet

The site's one offer is free: the **Family Kindness Sheet**, a printable with five kindness missions from the episodes, a spot to draw your family doing one kind thing, and a house-rule treaty to fill in together.

- **Plans and prices: none — because** the sheet is a free gift, not a product. There is nothing to buy on this site.
- **How a visitor gets it:** they enter their email (and, if they like, a first name) in the form on the page. The sheet is delivered by email (see Fulfillment below). The sheet itself lives on the site at `assets/kindness-sheet.html`.
- **The email delivery's true state:** live and proven — an on-submit automation sends the delivery email within about a minute (Fulfillment). A proposed upgrade (a confirmation page with an immediate download) exists as a mock-up in the studio's site-mods package and is **not live**; it waits on Joshua's approval.

## What the pipeline does — the visitor flow, end to end

1. The visitor lands on the page: a short branded entrance, the family cast lineup, and each family member's introduction.
2. They read what the Kindness Sheet is ("What's inside") and reach the signup form — "We'll send it ourselves."
3. They submit an email address (required) and a first name (optional).
4. The form's on-submit automation sends the delivery email with the sheet's link, from the family, in the family's voice.
5. The visitor opens the sheet, prints it, and sticks it on the fridge.
6. Onward paths on the same page: the kindness resources shelf (curated family kindness links) and the channel's socials.

## Architecture

A single static page plus its assets. No framework, no build step, no server code in this repo.

### Main modules — the exact tree inventory

- `README.md` — this file.
- `index.html` — the page itself: cast lineup and introductions, the "What's inside" card, the embedded signup form, the resources shelf, and the footer. It carries the site's one analytics script (Umami) and the feeling-standard motion layer (scroll-conducted reveals, the in-place form pop-out card, reduced-motion support).
- `assets/kindness-sheet.html` — the Family Kindness Sheet printable (the offer's deliverable).
- `assets/portrait-marcus.png` — Marcus, the dad.
- `assets/portrait-elena.png` — Elena, the mom.
- `assets/portrait-eli.png` — Eli, age 10.
- `assets/portrait-luna.png` — Luna, the baby of the family.

## Live surfaces

- **Website:** https://sinceretoons.pages.dev — serves capture-site v5.3, the fingerprinted bundle deployed 2026-11-02 (Build and deployment).
- **Instagram:** @sinceretoons
- **Threads:** @sinceretoons
- **YouTube:** @sinceretoons (https://www.youtube.com/@sinceretoons)
- Display name on social: **The Sincere Family**

All handles are spelled exactly as the studio's locked brand lexicon records them.

## Requirements

- **To view the site:** any modern browser. Nothing to install.
- **To work on the source:** a text editor and a way to serve a folder statically (below). No dependencies, no package manager — there is no build.

## Local development

Serve this folder with any static file server and open the page:

```
python3 -m http.server 8000
```

then visit `http://localhost:8000`. Two honest caveats: the embedded signup form is a Google Form iframe (it needs network access to Google to render), and analytics will not fire meaningfully against a local preview.

## Environment and secrets

**This site has no environment variables and no secrets — because** it is a static page with no server side. Specifically:

- The Umami analytics tag in `index.html` carries a website ID (`3ed5a70b-f989-4bd6-9c07-c1114defee39`). It is a public identifier printed in the served page, not a credential.
- **Credentials for the surrounding systems** (the Cloudflare Pages project, the Google account that owns the form) are held in the studio's secure vault. No keys, tokens, or passwords are stored in this repository, ever.

## Fulfillment — how the Kindness Sheet actually gets delivered

The delivery path, as it works today (email-only; this is the baseline experience):

1. The page embeds a **Google Form** ("Free Family Kindness Sheet" capture form; owner: the studio's Google account).
2. A bound **Apps Script** project ("Kindness Sheet Delivery") fires on every form submission.
3. It sends the delivery email via GmailApp: **From Sinceretoons <hello@sofritostudio.com>**, subject "Your Family Kindness Sheet is here", body in Marcus and Elena's voice with the sheet's link and the family's sign-off.
4. **Proven:** on 2026-11-01 a fresh submission produced the delivery email in the requester's inbox about one minute later, with no human touch.

Known shape limits, stated plainly: the automation sends on every submission (no duplicate-request handling yet), and there is no automated bounce detection. A proposed site-mods package (confirmation page with immediate download, a short email copy, duplicate and failure handling, and an inbox-receipt test before the email leg may be called operational) is prepared and **awaits Joshua's approval** — none of it is live.

## Validation and known launch requirements

Open items, named honestly (site-relevant only):

- **Profile links:** the channel's Instagram profile links still need Joshua's in-app edit to point at this site and the YouTube channel. The site itself is live; the pointer from the profile is the owed step.
- **Form title spelling:** the capture form's own public title misspells the channel's name (one letter missing). Reported 2026-11-06; the cure is a one-word edit in the form owner's account. The site and the delivery work regardless.
- **Delivery upgrade package:** the proposed confirmation/download experience and the email-service decision behind it are open (see Fulfillment). The current email-only delivery stays the baseline until Joshua approves a change.

## Build and deployment

- **Host:** Cloudflare Pages. **Route:** manual and gated — there is no CI deploy from this repo.
- A new version is built as its own version folder beside the current one (the live build's source folder is `capture-site-v5.3` in the studio workspace), bundled and fingerprinted (byte size + SHA-256), deployed on Joshua's word, and then **edge-verified** — the live read-back is the verdict, not the upload.
- **Source of truth:** the live build is what sinceretoons.pages.dev serves; this repository mirrors that build's exact source. Pushing here does not deploy anything.

## Security and operational notes

- The page stores nothing: no cookies of its own, no local database, no accounts. Signup data goes to the Google Form and nowhere else.
- External requests the page makes: its own assets, the Umami analytics script, and the embedded Google Form. Nothing else.
- Changes to this site follow the studio's web-pages SOP: delta-only builds on the untouched current version, a measured responsive gate, a brand spell gate, and edge verification before a version is called live.

## What is NOT here, and where it lives

- **Episode videos and the Season 1 compilation** — the studio's local workspace storage (video assets are not site source).
- **Render assets** — generation raws, act files, and finishing projects: the same local workspace storage, beside the episodes they belong to.
- **The signup form and its delivery automation** — the studio's Google account (see Fulfillment).
- **Credentials** — the studio's secure vault (see Environment and secrets).

## Further reading

The project's own governing documents live in the studio workspace, beside this repo's source folder:

- The **web-pages SOP** — how site versions are built, gated, and deployed.
- The **brand lexicon** — the locked spellings of every brand name and handle.
- The **production SOP** and the channel's hook ledger — how episodes are made, gated, and measured.
- The **site-mods package** — the proposed fulfillment upgrade, with its mock-ups and acceptance tests.
