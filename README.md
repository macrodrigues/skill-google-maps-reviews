# 🗺️ Google Maps Reviews Scraper

Scrape Google Maps reviews by search term using browser automation. No local API keys required, powered by [Camoufox](https://camoufox.com/) ✨

---

## 🚀 What It Does

This skill finds a place on Google Maps, opens its reviews, scrolls to collect them, optionally translates each review, and saves clean structured JSON.

1. 🌐 Opens Google Maps in Camoufox
2. 🔍 Searches for your place (name or address)
3. ⭐ Opens the **Reviews** tab and applies your sort order
4. 📜 Scrolls and extracts review cards from the page
5. 🌍 Translates reviews to your target language (default: English)
6. 💾 Writes a JSON file you can analyze, chart, or feed into AI workflows

Perfect for reputation tracking, competitor research, market analysis, and AI/RAG pipelines 🚀

---

## 📦 Prerequisites

- Python 3.x
- Install dependencies:

```bash
cd skill-google-maps-reviews
pip install -r requirements.txt
```

> Installs: `camoufox`, `dateparser`, `deep-translator`

- A working **Camoufox** setup on the machine (see Camoufox docs for browser/runtime requirements)

---

## 🖥️ Quick Start

```bash
python scrape.py "Calouste Gulbenkian Museum"
```

Output defaults to `reviews.json` in this directory.

### Recommended agent flow

When an agent uses this skill:

1. ✅ Ask for a specific place name or address if the search term is ambiguous
2. ⚙️ Pick `max_reviews`, `sort_by`, and `target_language` from the user request
3. 💾 Choose a useful output path, or use the default `reviews.json`
4. 🧪 Run the script and report where the JSON file was saved

### With options

```bash
python scrape.py "Starbucks Lisbon" \
  --max-reviews 200 \
  --sort-by "Newest" \
  --target-language en \
  --output my-reviews.json
```

### From repo root

```bash
python skill-google-maps-reviews/scrape.py "Descansadero de Marimateos"
```

### Config file

Copy `input.example.json`, edit values, then:

```bash
python scrape.py --config input.example.json
```

CLI flags override config fields when both are provided.

### Environment variable

```bash
export GOOGLE_MAPS_SEARCH_TERM="Calouste Gulbenkian Museum"
python scrape.py
```

---

## ☁️ Hosted Apify / MCP Option

This local skill does **not** require Apify. If you prefer hosted runs, scheduling, cloud storage, or want to connect the scraper through Apify MCP, use the hosted actor:

👉 [www.apify.com/dadhalfdev/google-maps-reviews-scraper](https://www.apify.com/dadhalfdev/google-maps-reviews-scraper)

Use the hosted Apify version when:

- 🔌 You want agents to call the scraper through an MCP-connected Apify account
- ☁️ You want the run to happen in the cloud instead of on your machine
- 📦 You want Apify datasets, exports, scheduling, or run history
- 🤝 You are integrating Google Maps review scraping into a larger automation workflows
---

## ⚙️ Parameters

| Parameter | CLI flag | Default | Description |
|-----------|----------|---------|-------------|
| Search term | positional / `GOOGLE_MAPS_SEARCH_TERM` | — | Place name or address (required) |
| Max reviews | `--max-reviews` | `200` | 50–300 |
| Sort order | `--sort-by` | `Newest` | `Newest`, `Most relevant`, `Highest rating`, `Lowest rating` |
| Target language | `--target-language` | `en` | ISO language code for translation |
| Output file | `--output` / `-o` | `reviews.json` | Path for JSON output |
| Debug browser | `--headed` | off | Show the browser window for debugging |
| Verbose | `--verbose` / `-v` | off | Debug logs |

---

## 📋 Output Format

Each review in the JSON array looks like:

```json
{
  "original_review": "Quiet, somewhat secluded. Inside very nicely decorated...",
  "translated_review": "Quiet, somewhat secluded. Inside very nicely decorated...",
  "english_review": "Quiet, somewhat secluded. Inside very nicely decorated...",
  "rating": 5,
  "source": "Google Maps",
  "raw_timestamp": "a month ago",
  "timestamp": "2026-02-03T22:32:39",
  "language": "de",
  "author_name": "Claudia Heinz",
  "author_id": "103070251665876657030",
  "author_profile_link": "https://www.google.com/maps/contrib/103070251665876657030?hl=en",
  "author_profile_picture": "https://lh3.googleusercontent.com/...",
  "author_review_count": 7,
  "author_local_guide_level": 3,
  "author_badge": "Local Guide"
}
```

---

## 💡 Use Cases

- **Reputation management** — monitor what customers say about your business
- **Competitor analysis** — compare review themes across nearby venues
- **Market research** — sample local sentiment before opening a location
- **AI / RAG pipelines** — use structured original + translated text in knowledge bases
- **🤖 AI agents** — feed live customer feedback into autonomous workflows
- **📚 Research datasets** — collect review text, ratings, dates, and reviewer metadata

---

## ✅ Pre-Flight Checklist

- [ ] Search term is specific enough (city or address helps disambiguate)
- [ ] `max_reviews` is between 50 and 300
- [ ] `sort_by` is one of `Newest`, `Most relevant`, `Highest rating`, or `Lowest rating`
- [ ] Output path is writable
- [ ] Use default headless mode, or add `--headed` only when debugging locally
- [ ] You allow several minutes for scrolling and translation

---

## ⚠️ Fragility Notice

Google Maps UI and CSS class names change without warning. If the script fails:

1. Open `scrape.py`
2. Inspect locators for the search box, Reviews tab, sort menu, and review cards
3. Update them to match the current Maps interface

---

## 🗂️ File Layout

```
skill-google-maps-reviews/
├── scrape.py            # Main automation script
├── requirements.txt     # Python dependencies
├── input.example.json   # Example config for --config
├── SKILL.md             # Cursor agent skill definition
└── README.md            # This file ✨
```

---

## 🙋 FAQ

**Q: Do I need a Google Maps URL?**  
A: No. Pass a search term; the script picks the first search result.

**Q: Does it export CSV?**  
A: Not built-in. Convert the JSON file with any spreadsheet tool or a small script.

**Q: Why is it slow?**  
A: The script scrolls the reviews panel and may translate each review via Google Translate.

**Q: Does it run headless?**  
A: Yes. Headless is the default. Use `--headed` only when you need to watch or debug the browser locally.

**Q: Can I use this through MCP instead of running locally?**  
A: Yes. Use the hosted Apify actor at [www.apify.com/dadhalfdev/google-maps-reviews-scraper](https://www.apify.com/dadhalfdev/google-maps-reviews-scraper) and connect it through Apify MCP.

---

Happy scraping! 🎉🗺️
