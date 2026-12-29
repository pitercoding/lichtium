import json
from datetime import datetime, timezone

from pydantic import BaseModel, field_validator


class ArticleBase(BaseModel):
    id: int
    title: str
    url: str
    published_at: datetime
    summary: str
    ai_summary: str | None
    key_points: list[str] | None
    category: str | None

    @field_validator("published_at")
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        # Dates read from SQLite have no time zone and are stored in UTC.
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc)

    @field_validator("key_points", mode="before")
    @classmethod
    def parse_key_points(cls, value):
        if value is None:
            return None

        if isinstance(value, str):
            return json.loads(value)

        return value


class ArticleListResponse(ArticleBase):
    pass


class ArticleResponse(ArticleBase):
    content: str


class ArticlePaginationResponse(BaseModel):
    items: list[ArticleListResponse]
    total: int
    limit: int
    offset: int