# Sinceretoons — site source

This repository holds the live site source for **Sinceretoons**, the 3D animated toon channel about the Sincere family — Marcus, Elena, Eli, and Luna. The site is the channel's front door: it introduces the family and gives away the free Family Kindness Sheet.

- **Live site:** https://sinceretoons.pages.dev
- **What it serves:** the capture site, version v5.3 — the fingerprinted bundle deployed to Cloudflare Pages on 2026-11-02 and verified live at the edge.
- **Handles:** @sinceretoons on Instagram, Threads, and YouTube. Display name: The Sincere Family.

## What this repo holds

The exact files the live site deploys from:

- `index.html` — the page (cast lineup, the Kindness Sheet signup, the kindness resources shelf)
- `assets/kindness-sheet.html` — the Family Kindness Sheet, the free printable the signup delivers
- `assets/portrait-marcus.png`, `assets/portrait-elena.png`, `assets/portrait-eli.png`, `assets/portrait-luna.png` — the family's canon portraits

## What it does NOT hold

Episode videos, render assets, the Season 1 compilation, and production files live elsewhere in the studio's workspace. This repo is site source only.

## How the site deploys

Deploys are manual and gated. A new version is built as its own folder beside the current one, bundled and fingerprinted (byte size + SHA-256), then deployed to Cloudflare Pages on Joshua's word and edge-verified — the live read-back is the verdict, not the upload. Pushing to this repository does not deploy anything; it keeps the source of the live build under version control.
