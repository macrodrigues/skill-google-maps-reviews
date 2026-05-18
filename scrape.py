"""Scrape Google Maps reviews by search term using Camoufox browser automation."""
# pylint: disable=W0718
import argparse
import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path

from camoufox import AsyncCamoufox
from dateparser import parse as dateparser_parse
from deep_translator import GoogleTranslator

_SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_PATH = _SCRIPT_DIR / "reviews.json"

SORT_OPTIONS = ("Newest", "Most relevant", "Highest rating", "Lowest rating")

log = logging.getLogger(__name__)


def parse_timestamp(value):
    """Parse timestamp (relative string, date string, or Unix) to ISO 8601."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        ts = value / 1000 if value > 1e12 else value
        try:
            return datetime.fromtimestamp(ts).strftime("%Y-%m-%dT%H:%M:%S")
        except (OSError, ValueError):
            return None
    parsed = dateparser_parse(str(value))
    return parsed.strftime("%Y-%m-%dT%H:%M:%S") if parsed else None


def parse_review_count(author_details):
    """Extract the number of author reviews from the profile metadata line."""
    if not author_details:
        return None

    match = re.search(r"([\d,.\s]+)\s+reviews?", author_details, re.IGNORECASE)
    if not match:
        return None

    digits = re.sub(r"\D", "", match.group(1))
    return int(digits) if digits else None


def parse_local_guide_level(author_details):
    """Extract a Local Guide level when Google renders it in author metadata."""
    if not author_details:
        return None

    match = re.search(r"Level\s+(\d+)", author_details, re.IGNORECASE)
    return int(match.group(1)) if match else None


def parse_rating(rating_label):
    """Extract a numeric star rating from labels like '5 stars'."""
    if not rating_label:
        return None

    match = re.search(r"(\d+(?:[.,]\d+)?)", rating_label)
    if not match:
        return None

    return float(match.group(1).replace(",", "."))


def parse_author_id(author_profile_link):
    """Extract the Google Maps contributor ID from an author profile URL."""
    if not author_profile_link:
        return None

    match = re.search(r"/contrib/(\d+)", author_profile_link)
    return match.group(1) if match else None


def translate_review(original_review, language, target_language):
    """Translate the review text while preserving the original on failures."""
    translated_review = original_review
    target_language = (target_language or "en").lower()
    language = (language or "").lower()

    if original_review and language != target_language:
        try:
            translator = GoogleTranslator(source="auto", target=target_language)
            translated_review = translator.translate(original_review)
            log.debug(
                "Translated review from %s to %s",
                language or "auto",
                target_language,
            )
        except Exception as exc:
            log.warning(
                "Failed to translate review from %s to %s: %s",
                language or "auto",
                target_language,
                exc,
            )

    return translated_review


async def expand_visible_reviews(page):
    """Click visible 'More' buttons so review text is fully rendered."""
    more_buttons = page.locator("button.w8nwRe[aria-expanded='false']")
    expanded_count = 0
    while await more_buttons.count() and expanded_count < 50:
        try:
            await more_buttons.first.click(timeout=1000)
            expanded_count += 1
        except Exception:
            break


async def extract_visible_reviews(
    page,
    processed_reviews,
    processed_review_ids,
    max_reviews,
    target_language,
):
    """Extract rendered Google Maps review cards from the page DOM."""
    await expand_visible_reviews(page)

    reviews = await page.locator("div.jftiEf, div.jJc9Ad").evaluate_all("""
        (cards) => cards.map((card) => {
            const text = (selector) =>
                card.querySelector(selector)?.textContent?.trim() || null;
            const attr = (selector, name) =>
                card.querySelector(selector)?.getAttribute(name) || null;

            const authorButton = card.querySelector(
                'button[data-href][data-review-id]');
            const reviewText = card.querySelector('.MyEned .wiI7pd');
            const rating = card.querySelector('.kvMYJc[aria-label]');
            const authorImage = card.querySelector('img.NBa7we');

            return {
                review_id: authorButton?.getAttribute('data-review-id')
                    || attr('[data-review-id]', 'data-review-id'),
                original_review: reviewText?.textContent?.trim() || null,
                rating_label: rating?.getAttribute('aria-label') || null,
                raw_timestamp: text('.rsqaWe'),
                language: card.querySelector('.MyEned[lang]')
                    ?.getAttribute('lang') || null,
                author_name: text('.d4r55'),
                author_details: text('.RfnDt'),
                author_profile_link: authorButton?.getAttribute('data-href')
                    || null,
                author_profile_picture: authorImage?.src || null,
                author_badge: text('.RfnDt')?.includes('Local Guide')
                    ? 'Local Guide'
                    : null,
            };
        }).filter((review) => review.review_id || review.original_review)
    """)

    known_review_keys = {
        (
            review.get("author_name"),
            review.get("raw_timestamp"),
            review.get("original_review"),
        )
        for review in processed_reviews
    }

    added_count = 0
    for review in reviews:
        if len(processed_reviews) >= max_reviews:
            log.info("Maximum reviews (%d) reached. Stopping processing.", max_reviews)
            break

        review_id = review.get("review_id")
        if review_id and review_id in processed_review_ids:
            continue
        review_key = (
            review.get("author_name"),
            review.get("raw_timestamp"),
            review.get("original_review"),
        )
        if review_key in known_review_keys:
            continue

        original_review = review.get("original_review")
        language = review.get("language")
        translated_review = translate_review(
            original_review, language, target_language
        )
        author_details = review.get("author_details")
        raw_timestamp = review.get("raw_timestamp")

        review_data = {
            "review_id": review_id,
            "original_review": original_review,
            "translated_review": translated_review,
            "english_review": translated_review,
            "rating": parse_rating(review.get("rating_label")),
            "source": "Google Maps",
            "raw_timestamp": raw_timestamp,
            "timestamp": parse_timestamp(raw_timestamp),
            "language": language,
            "author_name": review.get("author_name"),
            "author_id": parse_author_id(review.get("author_profile_link")),
            "author_profile_link": review.get("author_profile_link"),
            "author_profile_picture": review.get("author_profile_picture"),
            "author_review_count": parse_review_count(author_details),
            "author_local_guide_level": parse_local_guide_level(author_details),
            "author_badge": review.get("author_badge"),
        }

        processed_reviews.append(review_data)
        if review_id:
            processed_review_ids.add(review_id)
        known_review_keys.add(review_key)
        added_count += 1

    log.info("Extracted %d new reviews from visible HTML cards.", added_count)
    return added_count


async def scrape_reviews(
    search_term: str,
    max_reviews: int = 200,
    sort_by: str = "Newest",
    target_language: str = "en",
    headless: bool = True,
) -> list[dict]:
    """Search Google Maps and return scraped reviews."""
    processed_reviews: list[dict] = []
    processed_review_ids: set[str] = set()
    page = None
    setup_succeeded = False

    async with AsyncCamoufox(
        os="windows",
        humanize=False,
        headless=headless,
        window=(1280, 720),
    ) as browser:
        for _ in range(4):
            try:
                log.info("Creating a new page with Camoufox")
                page = await browser.new_page(locale="en-US")
                log.info("Opening Google Maps")

                await page.goto(
                    "https://www.google.com/maps/@42.28083,-103.8629411,"
                    "4.39z?hl=en&entry=ttu",
                    timeout=5000,
                )

                try:
                    await page.locator("text='Reject all'").first.click(timeout=3000)
                    log.info("Cookies rejected")
                except Exception:
                    pass

                await page.get_by_role("combobox").fill(search_term, timeout=5000)
                await page.wait_for_timeout(2000)
                log.info("Search term filled")

                await page.get_by_role("row").nth(0).click(timeout=5000)

                try:
                    await page.locator("text='Reviews'").first.click(timeout=5000)
                    log.info("Reviews tab clicked")
                except Exception:
                    log.info("Reviews tab not found, clicking on first article")
                    await page.get_by_role("article").first.click(timeout=5000)
                    await page.wait_for_timeout(2000)
                    await page.locator("text='Reviews'").first.click(timeout=5000)
                    log.info("Reviews tab clicked")

                try:
                    await page.get_by_label("Sort reviews").click(timeout=5000)
                    log.info("Sort reviews button clicked")
                except Exception:
                    await page.locator("button.HQzyZ").last.click(timeout=5000)
                    log.info("Sort reviews button clicked")

                await page.wait_for_timeout(2000)
                await page.get_by_role("menuitemradio").filter(
                    has_text=sort_by
                ).click(timeout=5000)
                log.info("Sort by %r selected", sort_by)

                await page.wait_for_timeout(2000)
                await extract_visible_reviews(
                    page,
                    processed_reviews,
                    processed_review_ids,
                    max_reviews,
                    target_language,
                )
                setup_succeeded = True
                break
            except Exception as exc:
                log.error("Error scraping Google Maps reviews: %s", exc)
                log.info("Trying again...")
                continue

        if not setup_succeeded or page is None:
            raise RuntimeError(
                f"Failed to open reviews for {search_term!r} after 4 attempts"
            )

        counter = 0
        await page.mouse.wheel(0, 5000)
        await page.wait_for_timeout(2000)

        while True:
            log.info("Number of reviews scraped: %s", len(processed_reviews))
            if len(processed_reviews) >= max_reviews:
                break

            review_cards = page.locator("div.jftiEf, div.jJc9Ad")
            if not await review_cards.count():
                log.error("No review cards found, stopping")
                break

            last_review = review_cards.last
            await last_review.scroll_into_view_if_needed()
            log.info("Scrolling page")
            await page.mouse.wheel(0, 5000)

            new_reviews = await extract_visible_reviews(
                page,
                processed_reviews,
                processed_review_ids,
                max_reviews,
                target_language,
            )
            if new_reviews:
                counter = 0
            else:
                log.warning("No new reviews found, retrying...")
                counter += 1
                if counter > 8:
                    log.error("Max retries reached, stopping")
                    break

    return processed_reviews[:max_reviews]


def write_reviews(reviews: list[dict], output_path: Path) -> None:
    """Write reviews to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(reviews, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def load_config(config_path: Path) -> dict:
    """Load scrape options from a JSON config file."""
    data = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Config must be a JSON object: {config_path}")
    return data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Scrape Google Maps reviews for a place by search term "
            "(browser automation with Camoufox)."
        ),
    )
    parser.add_argument(
        "search_term",
        nargs="?",
        help='Place to search (e.g. "Calouste Gulbenkian Museum")',
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="JSON file with search_term, max_reviews, sort_by, target_language",
    )
    parser.add_argument(
        "--max-reviews",
        type=int,
        default=200,
        help="Maximum reviews to collect (1–300, default: 200)",
    )
    parser.add_argument(
        "--sort-by",
        choices=SORT_OPTIONS,
        default="Newest",
        help="Review sort order (default: Newest)",
    )
    parser.add_argument(
        "--target-language",
        default="en",
        help="ISO language code to translate reviews into (default: en)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"Output JSON path (default: {DEFAULT_OUTPUT_PATH.name})",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Show the browser window for debugging",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable debug logging",
    )
    return parser


def resolve_options(args: argparse.Namespace) -> dict:
    """Merge CLI args with optional JSON config."""
    options = {
        "search_term": args.search_term,
        "max_reviews": args.max_reviews,
        "sort_by": args.sort_by,
        "target_language": args.target_language,
        "output": args.output,
        "headless": not args.headed,
    }

    if args.config is not None:
        config_path = args.config.resolve()
        if not config_path.is_file():
            raise SystemExit(f"Config file not found: {config_path}")
        config = load_config(config_path)
        for key in ("search_term", "max_reviews", "sort_by", "target_language"):
            if key in config and config[key] is not None:
                options[key] = config[key]
        if "output" in config and config["output"]:
            options["output"] = Path(config["output"])

    search_term = (options.get("search_term") or "").strip()
    if not search_term:
        search_term = os.environ.get("GOOGLE_MAPS_SEARCH_TERM", "").strip()
    if not search_term:
        raise SystemExit(
            "Provide a search_term as a positional argument, in --config, "
            "or via GOOGLE_MAPS_SEARCH_TERM."
        )

    max_reviews = int(options["max_reviews"])
    if max_reviews < 1 or max_reviews > 300:
        raise SystemExit("max_reviews must be between 1 and 300.")

    sort_by = options["sort_by"]
    if sort_by not in SORT_OPTIONS:
        raise SystemExit(f"sort_by must be one of: {', '.join(SORT_OPTIONS)}")

    output_path = Path(options["output"]).resolve()

    return {
        "search_term": search_term,
        "max_reviews": max_reviews,
        "sort_by": sort_by,
        "target_language": str(options["target_language"]).lower(),
        "output": output_path,
        "headless": bool(options["headless"]),
    }


async def async_main(options: dict) -> None:
    reviews = await scrape_reviews(
        search_term=options["search_term"],
        max_reviews=options["max_reviews"],
        sort_by=options["sort_by"],
        target_language=options["target_language"],
        headless=options["headless"],
    )
    write_reviews(reviews, options["output"])
    print(f"Saved {len(reviews)} reviews to {options['output']}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )
    options = resolve_options(args)
    import asyncio

    asyncio.run(async_main(options))


if __name__ == "__main__":
    main()
