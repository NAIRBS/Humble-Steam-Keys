# Humble Steam Keys

**Browse the shelf: https://nairbs.github.io/Humble-Steam-Keys/**

A browsable shelf of spare Steam keys from Humble Choice and other Humble bundles, for giveaways and trades. Each game has its Steam cover, screenshots, description, genres, Steam price and review count, with links to Steam, SteamDB, Barter.vg and IsThereAnyDeal.

The site is a static page in `site/`. GitHub Actions deploys it to GitHub Pages on every push to `main` that changes `site/` (see `.github/workflows/pages.yml`). It can also be run by hand from the Actions tab.

**No key codes are stored in this repo or on the page.**

## Data snapshot

Game details, prices and images were downloaded from the Steam store on **22 December 2026**. They don't update by themselves. Prices are Steam US prices, with any discounts from that day, and a key usually trades for much less.

## Refreshing the data

Requires Python 3 and Pillow (`pip install pillow`). Run from the repo root:

1. Edit `data/games.tsv` (columns: name, bundle, note).
2. `python tools/resolve.py .` matches new names to Steam app IDs in `data/matches.json`. Check low-scoring matches and fix the `id` by hand.
3. Delete `data/details.json` to refetch everything, or keep it to fetch only new games. Then run `python tools/fetch.py .`. It is slow on purpose, because Steam rate-limits.
4. `python tools/strips.py .` builds one image strip per game in `site/s/`.
5. `python tools/build.py .` writes `site/data.json`.
6. Update the snapshot date in `site/index.html` (the header note and the sale price box) and this README, then commit and push.

`site/img/` holds the raw downloaded images and is not committed.
