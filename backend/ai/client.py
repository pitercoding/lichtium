import os

from dotenv import load_dotenv
from openai import OpenAI
from typing import Literal
from pydantic import BaseModel, Field


load_dotenv()


api_key = os.getenv("OPENAI_API_KEY")

# Models get retired, so it can be changed without touching the code.
MODEL = os.getenv("OPENAI_MODEL") or "gpt-6-luna"

if not api_key:
    raise ValueError(
        "OPENAI_API_KEY is not configured."
    )


client = OpenAI(
    api_key=api_key
)


# Size of the title columns; PostgreSQL rejects longer values.
TITLE_MAX_LENGTH = 500


class TitleTranslation(BaseModel):
    title: str


class ArticleAnalysis(BaseModel):
    title: str
    summary: str
    key_points: list[str] = Field(
        min_length=3,
        max_length=3,
    )
    category: Literal[
        "AI",
        "Programming",
        "Technology",
        "Business",
        "Science",
        "Security",
    ]


def analyze_article(prompt: str) -> ArticleAnalysis:
    response = client.responses.parse(
        model=MODEL,
        input=prompt,
        text_format=ArticleAnalysis,
        reasoning={"effort": "low"},
    )

    return response.output_parsed


def translate_title(title: str) -> str:
    response = client.responses.parse(
        model=MODEL,
        input=(
            "Translate this Brazilian Portuguese news headline into English. "
            "Keep the names of products and companies.\n\n"
            f"Headline: {title}"
        ),
        text_format=TitleTranslation,
        # Translation needs little reasoning, which is billed as output.
        reasoning={"effort": "none"},
    )

    return response.output_parsed.title.strip()[:TITLE_MAX_LENGTH]
