---
name: google-maps-reviews
description: >-
  Scrapes Google Maps reviews for a place by search term using Camoufox browser
  automation and skill-google-maps-reviews/scrape.py. Use when the user wants
  Google Maps reviews, business reputation data, competitor review analysis,
  or to run scrape.py for a restaurant, hotel, shop, or address.
disable-model-invocation: true
---

# Scrape Google Maps reviews

## What runs

From the repository root (or any working directory), execute `scrape.py` in `skill-google-maps-reviews/`. The script opens Google Maps in Camoufox headless by default, searches for the place, opens the Reviews tab, scrolls to load reviews, optionally translates them, and writes a JSON file.

## Prerequisites

- Python 3.x with dependencies from `skill-google-maps-reviews/requirements.txt` (`camoufox`, `dateparser`, `deep-translator`).
- Camoufox/browser setup that `AsyncCamoufox` expects on the machine.

## Input

Provide a **search term** (place name or address). No Google Maps URL is required.

| Source | Example |
|--------|---------|
| Positional argument | `"Calouste Gulbenkian Museum"` |
| `--config` JSON file | see `input.example.json` |
| Environment variable | `GOOGLE_MAPS_SEARCH_TERM` |

### Options

| Flag / field | Default | Notes |
|--------------|---------|-------|
| `--max-reviews` / `max_reviews` | `200` | Integer 50–300 |
| `--sort-by` / `sort_by` | `Newest` | `Newest`, `Most relevant`, `Highest rating`, `Lowest rating` |
| `--target-language` / `target_language` | `en` | ISO code; reviews are translated when language differs |
| `--output` / `-o` | `reviews.json` | JSON array output path |
| `--verbose` / `-v` | off | Debug logging |

## Command

```bash
cd /path/to/automation/skill-google-maps-reviews
python scrape.py "Starbucks Lisbon"
```

With options:

```bash
python scrape.py "Calouste Gulbenkian Museum" \
  --max-reviews 200 \
  --sort-by "Newest" \
  --target-language en \
  --output reviews.json
```

From repo root:

```bash
python skill-google-maps-reviews/scrape.py "Descansadero de Marimateos"
```

Using a config file (CLI flags override config values when both are set):

```bash
python scrape.py --config skill-google-maps-reviews/input.example.json
```

## Output

JSON array at the chosen `--output` path. Each review includes:

- `review_id`, `original_review`, `translated_review`, `english_review`
- `rating`, `source`, `raw_timestamp`, `timestamp`, `language`
- `author_name`, `author_id`, `author_profile_link`, `author_profile_picture`
- `author_review_count`, `author_local_guide_level`, `author_badge`

After a successful run, the script prints: `Saved N reviews to /path/to/reviews.json`.

## Agent checklist

- [ ] Confirm the search term with the user when ambiguous (common names, multiple locations).
- [ ] Pick `--max-reviews`, `--sort-by`, and `--target-language` from the user request or use defaults.
- [ ] Write output to a path the user asked for; otherwise default `reviews.json` next to `scrape.py`.
- [ ] Treat the run as **live headless browser automation** — it may take several minutes.
- [ ] If scraping fails, inspect selectors in `scrape.py` (`div.jftiEf`, Reviews tab, sort menu) — Google Maps UI changes often.

## Fragility

Google Maps DOM classes and UI strings change. If navigation or extraction fails, compare `scrape.py` locators against the current Maps reviews panel.
