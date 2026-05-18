# 🗺️ Google Maps Reviews Skill

Give AI agents and automation harnesses a simple way to collect real customer feedback from Google Maps.

Just provide a **search term** (like `"Jardin Japonais, Toulouse"` or `"Starbucks Lisbon"`), and the skill finds the place on Google Maps, extracts up to 300 reviews, translates them into **the language you choose** (English by default), and returns clean JSON that agents can analyze, summarize, classify, store, or pass to another tool.

![Google Maps](https://i.ibb.co/spGwyJ3V/Screenshot-From-2026-05-19-00-38-06.png)

---

## 🤖 Perfect for

- **Monitor reputation:** Pull recent reviews for a business, summarize themes, and flag urgent complaints.
- **Analyze competitors:** Compare what customers love or dislike across restaurants, hotels, shops, clinics, or local services.
- **Research markets:** Check neighborhood demand, customer expectations, and service gaps before making a recommendation.
- **Score sentiment:** Feed review text into sentiment, topic, or classification pipelines.
- **Power RAG:** Store original + translated reviews in a knowledge base for customer insight retrieval.
- **Run workflows:** Combine review scraping with reports, dashboards, CRM updates, alerts, or follow-up drafts.

---

## 🧠 What the skill gives

- 🔍 **Search & Go:** The agent only needs a place name or address. No Google Maps URL is required.
- 🌍 **Translation-ready data:** Each review keeps the `original_review` and adds `translated_review`.
- ⏱️ **Normalized dates:** Relative timestamps like `"6 hours ago"` become sortable ISO timestamps.
- 👤 **Reviewer metadata:** Includes author name, profile link, review count, profile picture, and Local Guide level when available.
- 💾 **Structured JSON:** Easy to parse in Cursor, MCP harnesses, LangChain, CrewAI, OpenClaw, custom scripts, or RAG ingestion jobs.
- 🖥️ **Headless by default:** Designed for background agent execution. Use `--headed` only when debugging locally.

---

## 📦 What's inside the data?

For every single review, you will get:

- **The Text:** Both the `original_review` and the `translated_review`.
- **The Date:** The exact parsed `timestamp` (ISO format) and the `raw_timestamp` (`"3 weeks ago"`).
- **The Score:** The star `rating` (1 to 5) and the detected `language`.
- **The Reviewer:** Their name, profile link, total review count, and Local Guide level.

---

## ☁️ Hosted Apify / MCP Option

This local skill does **not** require Apify. If an agent harness prefers hosted runs, scheduling, cloud storage, CSV/Excel exports, or MCP tool access, use the hosted actor:

👉 [www.apify.com/dadhalfdev/google-maps-reviews-scraper](https://www.apify.com/dadhalfdev/google-maps-reviews-scraper)

For MCP harnesses, connect the Apify actor as a tool and pass the same core input fields: `search_term`, `max_reviews`, `sort_by`, and `target_language`.