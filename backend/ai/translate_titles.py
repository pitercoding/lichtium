"""Translates the titles of articles analyzed before titles were translated.

Sends only the title to OpenAI, one request per article. It has a cost, so use
--limit to check a few translations first.
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).resolve().parent.parent)
)

from ai.client import translate_title
from database import (
    get_articles_without_title_translation,
    update_article_title_en,
)
from pipeline.run import configure_logging


logger = logging.getLogger(__name__)


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--limit",
        type=int,
        help="translate at most this many titles",
    )
    args = parser.parse_args(argv)

    configure_logging()

    articles = get_articles_without_title_translation()
    logger.info("Titles without translation: %d", len(articles))

    for article in articles[:args.limit]:
        try:
            title_en = translate_title(article.title)

        except Exception as error:
            logger.error("Translation failed: %s", error)
            continue

        update_article_title_en(article.id, title_en)
        logger.info("%s -> %s", article.title, title_en)


if __name__ == "__main__":
    main()
