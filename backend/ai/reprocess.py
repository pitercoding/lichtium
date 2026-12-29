"""Runs only the AI analysis, over articles that have content but none yet."""

import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).resolve().parent.parent)
)

from pipeline.run import analyze_articles, configure_logging


def main():
    configure_logging()
    analyze_articles()


if __name__ == "__main__":
    main()
