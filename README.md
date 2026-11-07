# Sinceretoons — site source

## 1. What this project is

Sinceretoons is a 3D animated toon channel about the Sincere family — Marcus, Elena, Eli, and Luna. It publishes short family comedy skits (about 30 seconds each), every one built around a kind point a parent can pass on: noticing the small things, telling the truth, making room for everybody. It is made for parents and families.

**Status: live.** Season 1 — 20 episodes — is published on Instagram, and the full Season 1 compilation is live on YouTube as the channel's front door there. This repository serves the channel's website: the front door that introduces the family and gives away the free Family Kindness Sheet, a printable of five kindness missions from the episodes.

## 2. Live surfaces

- **Website:** https://sinceretoons.pages.dev — serves capture-site v5.3, the fingerprinted bundle deployed to Cloudflare Pages on 2026-11-02 and verified live at the edge.
- **Instagram:** @sinceretoons
- **Threads:** @sinceretoons
- **YouTube:** @sinceretoons (https://www.youtube.com/@sinceretoons)
- Display name on social: **The Sincere Family**

All handles are spelled exactly as the studio's locked brand lexicon records them.

## 3. What this repo contains

Every file in the tree, named — nothing unexplained:

- `README.md` — this file.
- `index.html` — the page itself: the family cast lineup, the Kindness Sheet signup, the "What's inside" card, and the kindness resources shelf.
- `assets/kindness-sheet.html` — the Family Kindness Sheet: the free printable the signup promises and delivers (five kindness missions, a draw-your-family page, and a house-rule treaty).
- `assets/portrait-marcus.png` — Marcus, the dad.
- `assets/portrait-elena.png` — Elena, the mom.
- `assets/portrait-eli.png` — Eli, age 10.
- `assets/portrait-luna.png` — Luna, the baby of the family.

## 4. What is NOT here, and where it lives

- **Episode videos and the Season 1 compilation** — kept in the studio's local workspace storage, not in this repo (video assets are not site source).
- **Render assets** — generation raws, act files, and finishing projects live in the same local workspace storage, beside the episodes they belong to.
- **The signup form and its delivery automation** — the form embedded in the page, and the automation that emails the Kindness Sheet, live in the studio's Google account, not in this repo.
- **Credentials** — held in the studio's secure vault. No keys, tokens, or passwords are stored in this repository, ever.

## 5. How it runs

The site is plain static HTML, CSS, and JavaScript — no framework, no build step. It is hosted on **Cloudflare Pages**.

Deploys are manual and gated: a new version is built as its own folder beside the current one, bundled and fingerprinted (byte size + SHA-256), deployed on Joshua's word, and then edge-verified — the live read-back is the verdict, not the upload. This repository is the source of record for the live build; pushing here does not deploy anything.
