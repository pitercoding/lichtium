import json
import logging
import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).resolve().parent.parent)
)

from ai.client import TITLE_MAX_LENGTH, analyze_article
from ai.prepare import create_article_prompt
from database import (
    create_tables,
    get_articles_without_analysis,
    get_articles_without_content,
    save_article,
    update_article_analysis,
    update_article_content,
)
from scraper.rss import fetch_article_content, fetch_news, is_news_article


logger = logging.getLogger(__name__)


FEED_URLS = [
    "https://tecnoblog.net/feed/",
]


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    # Keeps the HTTP client of the OpenAI SDK from logging every request.
    logging.getLogger("httpx2").setLevel(logging.WARNING)


def ingest_articles(feed_urls: list[str]) -> dict:
    new_articles = 0
    existing_articles = 0
    skipped_articles = 0
    failed_feeds = 0

    for feed_url in feed_urls:
        logger.info("Fetching feed: %s", feed_url)

        try:
            articles = fetch_news(feed_url)

        except Exception as error:
            failed_feeds += 1
            logger.error("Feed failed: %s", error)
            continue

        logger.info("Found %d articles.", len(articles))

        for article in articles:
            if not is_news_article(article["url"]):
                skipped_articles += 1
                continue

            was_saved = save_article(
                {**article, "content": ""}
            )

            if was_saved:
                new_articles += 1
                logger.info("Saved: %s", article["title"])
            else:
                existing_articles += 1

    return {
        "new": new_articles,
        "existing": existing_articles,
        "skipped": skipped_articles,
        "failed_feeds": failed_feeds,
    }


def extract_contents() -> dict:
    articles = get_articles_without_content()

    logger.info("Articles without content: %d", len(articles))

    extracted = 0
    failed = 0

    for article in articles:
        logger.info("Fetching content: %s", article.title)

        try:
            content = fetch_article_content(article.url)

        except Exception as error:
            failed += 1
            logger.error("Content extraction failed: %s", error)
            continue

        if not content:
            failed += 1
            logger.warning("Content not found: %s", article.url)
            continue

        update_article_content(
            article_id=article.id,
            content=content,
        )

        extracted += 1

    return {
        "extracted": extracted,
        "failed": failed,
    }


def analyze_articles() -> dict:
    articles = get_articles_without_analysis()

    logger.info("Articles without AI analysis: %d", len(articles))

    analyzed = 0
    failed = 0

    for article in articles:
        logger.info("Analyzing: %s", article.title)

        try:
            prompt = create_article_prompt(
                title=article.title,
                summary=article.summary,
                content=article.content,
            )

            analysis = analyze_article(prompt)

            key_points_json = json.dumps(
                analysis.key_points,
                ensure_ascii=False,
            )

            update_article_analysis(
                article_id=article.id,
                title_en=analysis.title.strip()[:TITLE_MAX_LENGTH] or None,
                ai_summary=analysis.summary,
                key_points=key_points_json,
                category=analysis.category,
            )

            analyzed += 1

        except Exception as error:
            failed += 1
            logger.error("Analysis failed: %s", error)

    return {
        "analyzed": analyzed,
        "failed": failed,
    }


def main():
    configure_logging()
    create_tables()

    logger.info("=== Phase A: ingestion ===")
    ingestion = ingest_articles(FEED_URLS)

    logger.info("=== Phase B: content extraction ===")
    extraction = extract_contents()

    logger.info("=== Phase C: AI analysis ===")
    analysis = analyze_articles()

    logger.info("=== Summary ===")
    logger.info("New articles: %d", ingestion["new"])
    logger.info("Existing articles: %d", ingestion["existing"])
    logger.info("Skipped (not news): %d", ingestion["skipped"])
    logger.info("Failed feeds: %d", ingestion["failed_feeds"])
    logger.info("Contents extracted: %d", extraction["extracted"])
    logger.info("Content failures: %d", extraction["failed"])
    logger.info("Articles analyzed: %d", analysis["analyzed"])
    logger.info("Analysis failures: %d", analysis["failed"])


if __name__ == "__main__":
    main()
