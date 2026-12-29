import json
from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_validator


class ArticleResponse(BaseModel):
    id: int
    title: str = Field(
        validation_alias="display_title",
        description="Title in English.",
    )
    original_title: str = Field(
        validation_alias="title",
        description="Title as published by the source.",
    )
    url: str = Field(description="Original article at the source.")
    published_at: datetime = Field(description="Publication date in UTC.")
    ai_summary: str = Field(description="Summary written by AI, in English.")
    key_points: list[str] | None = Field(
        description="Main points extracted by AI."
    )
    category: str | None = Field(description="Category assigned by AI.")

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


class ArticlePaginationResponse(BaseModel):
    items: list[ArticleResponse]
    total: int = Field(description="Articles matching the filters.")
    limit: int
    offset: int


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str