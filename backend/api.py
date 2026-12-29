from fastapi import FastAPI, HTTPException, Path, Query

from database import (
    count_articles,
    get_article_by_id,
    get_articles,
    get_categories,
)
from schemas import (
    ArticlePaginationResponse,
    ArticleResponse,
    ErrorResponse,
    HealthResponse,
)


# Largest value accepted for IDs and offsets: a 32-bit database integer.
MAX_INTEGER = 2**31 - 1


TAGS = [
    {
        "name": "articles",
        "description": "News articles that already have an AI analysis.",
    },
    {
        "name": "categories",
        "description": "Categories assigned by the AI analysis.",
    },
    {
        "name": "system",
        "description": "Service status.",
    },
]


app = FastAPI(
    title="Lichtium API",
    description=(
        "Read-only API for technology news with AI-generated summaries, "
        "key points and categories. The full text stays at the original "
        "source, linked by the `url` field."
    ),
    version="1.0.0",
    openapi_tags=TAGS,
)


@app.get(
    "/articles",
    response_model=ArticlePaginationResponse,
    tags=["articles"],
    summary="List articles",
)
def list_articles(
    category: str | None = Query(
        default=None,
        description="Exact category name, as returned by /categories.",
    ),
    search: str | None = Query(
        default=None,
        description="Case-insensitive text to find in titles and summaries.",
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of articles to return.",
    ),
    offset: int = Query(
        default=0,
        ge=0,
        le=MAX_INTEGER,
        description="Number of articles to skip.",
    ),
):
    """Return analyzed articles, newest first, one page at a time."""
    articles = get_articles(
        category=category,
        search=search,
        limit=limit,
        offset=offset,
        analyzed_only=True,
    )

    total = count_articles(
        category=category,
        search=search,
        analyzed_only=True,
    )

    return {
        "items": articles,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@app.get(
    "/categories",
    response_model=list[str],
    tags=["categories"],
    summary="List categories",
)
def list_categories():
    """Return the categories in use, in alphabetical order."""
    return get_categories()


@app.get(
    "/articles/{article_id}",
    response_model=ArticleResponse,
    tags=["articles"],
    summary="Get an article",
    responses={
        404: {
            "model": ErrorResponse,
            "description": "No analyzed article has this ID.",
        },
    },
)
def get_article(
    article_id: int = Path(
        le=MAX_INTEGER,
        description="ID of the article.",
    ),
):
    """Return one analyzed article."""
    article = get_article_by_id(article_id)

    # Articles become public only after the AI analysis.
    if not article or article.ai_summary is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return article


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["system"],
    summary="Health check",
)
def health():
    """Report that the service is running, without querying the database."""
    return {"status": "ok"}
