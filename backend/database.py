import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from models import Article, Base


load_dotenv()


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "news.db"
DEFAULT_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"


def get_database_url() -> str:
    return os.getenv("DATABASE_URL") or DEFAULT_DATABASE_URL


def build_engine(url: str):
    connect_args = {}

    # SQLite-only option; FastAPI may use a connection from another thread.
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    # pool_pre_ping replaces connections closed by a suspended database.
    return create_engine(
        url,
        connect_args=connect_args,
        pool_pre_ping=True,
    )


DATABASE_URL = get_database_url()

# data/ is not versioned, and SQLite does not create missing folders.
if DATABASE_URL == DEFAULT_DATABASE_URL:
    DATABASE_PATH.parent.mkdir(exist_ok=True)

engine = build_engine(DATABASE_URL)


def create_tables():
    Base.metadata.create_all(engine)


def _find_article_by_url(session: Session, url: str) -> Article | None:
    statement = select(Article).where(
        Article.url == url
    )

    return session.execute(statement).scalar_one_or_none()


def _apply_article_filters(
    statement,
    category: str | None,
    search: str | None,
    analyzed_only: bool = False,
):
    if analyzed_only:
        statement = statement.where(
            Article.ai_summary.is_not(None)
        )

    if category:
        statement = statement.where(
            Article.category == category
        )

    if search:
        # autoescape: "%" and "_" typed by the user are not wildcards.
        statement = statement.where(
            Article.title.icontains(search, autoescape=True)
            | Article.title_en.icontains(search, autoescape=True)
            | Article.ai_summary.icontains(search, autoescape=True)
        )

    return statement


def article_exists(url: str) -> bool:
    with Session(engine) as session:
        return _find_article_by_url(session, url) is not None


def save_article(article_data: dict) -> bool:
    with Session(engine) as session:
        if _find_article_by_url(session, article_data["url"]):
            return False

        article = Article(**article_data)

        session.add(article)
        session.commit()

        return True


def get_articles(
    category: str | None = None,
    search: str | None = None,
    limit: int | None = None,
    offset: int | None = None,
    analyzed_only: bool = False,
):
    with Session(engine) as session:
        statement = select(Article).order_by(
            Article.published_at.desc(),
            Article.id.desc(),
        )

        statement = _apply_article_filters(
            statement,
            category,
            search,
            analyzed_only,
        )

        if limit is not None:
            statement = statement.limit(limit)

        if offset is not None:
            statement = statement.offset(offset)

        result = session.execute(statement)

        return result.scalars().all()


def get_articles_without_analysis():
    with Session(engine) as session:
        statement = select(Article).where(
            Article.ai_summary.is_(None),
            Article.content != "",
        )

        result = session.execute(statement)

        return result.scalars().all()


def get_articles_without_title_translation():
    with Session(engine) as session:
        statement = (
            select(Article)
            .where(
                Article.ai_summary.is_not(None),
                Article.title_en.is_(None),
            )
            .order_by(Article.published_at.desc())
        )

        return session.execute(statement).scalars().all()


def update_article_title_en(article_id: int, title_en: str):
    with Session(engine) as session:
        article = session.get(Article, article_id)

        if not article:
            return False

        article.title_en = title_en

        session.commit()

        return True


def get_articles_without_content():
    with Session(engine) as session:
        statement = select(Article).where(
            Article.content == ""
        )

        result = session.execute(statement)

        return result.scalars().all()


def get_article_by_url(url: str):
    with Session(engine) as session:
        return _find_article_by_url(session, url)


def get_article_by_id(article_id: int):
    with Session(engine) as session:
        statement = select(Article).where(
            Article.id == article_id
        )

        return session.execute(statement).scalar_one_or_none()


def get_categories():
    with Session(engine) as session:
        statement = (
            select(Article.category)
            .distinct()
            .where(Article.category.is_not(None))
            .order_by(Article.category)
        )

        result = session.execute(statement)

        return result.scalars().all()


def count_articles(
    category: str | None = None,
    search: str | None = None,
    analyzed_only: bool = False,
):
    with Session(engine) as session:
        statement = select(
            func.count(Article.id)
        )

        statement = _apply_article_filters(
            statement,
            category,
            search,
            analyzed_only,
        )

        return session.execute(statement).scalar_one()


def update_article_content(article_id: int, content: str):
    with Session(engine) as session:
        article = session.get(Article, article_id)

        if not article:
            return False

        article.content = content

        session.commit()

        return True


def update_article_analysis(
    article_id: int,
    ai_summary: str,
    key_points: str,
    category: str,
    title_en: str | None = None,
):
    with Session(engine) as session:
        article = session.get(Article, article_id)

        if not article:
            return False

        article.title_en = title_en
        article.ai_summary = ai_summary
        article.key_points = key_points
        article.category = category

        session.commit()

        return True


if __name__ == "__main__":
    create_tables()
    print("Database tables created.")
    