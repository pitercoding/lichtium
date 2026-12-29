from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from ai import client as ai_client
from ai.client import (
    ArticleAnalysis,
    TitleTranslation,
    analyze_article,
    translate_title,
)


ALLOWED_CATEGORIES = [
    "AI",
    "Programming",
    "Technology",
    "Business",
    "Science",
    "Security",
]


def _make_analysis_data(**overrides):
    data = {
        "title": "A short title",
        "summary": "A short summary.",
        "key_points": ["one", "two", "three"],
        "category": "AI",
    }

    data.update(overrides)

    return data


@pytest.mark.parametrize("category", ALLOWED_CATEGORIES)
def test_article_analysis_accepts_allowed_categories(category):
    analysis = ArticleAnalysis(**_make_analysis_data(category=category))

    assert analysis.category == category


@pytest.mark.parametrize(
    "category",
    ["Sports", "ai", "", "Tecnologia"],
)
def test_article_analysis_rejects_unknown_categories(category):
    with pytest.raises(ValidationError):
        ArticleAnalysis(**_make_analysis_data(category=category))


@pytest.mark.parametrize(
    "key_points",
    [
        [],
        ["one"],
        ["one", "two"],
        ["one", "two", "three", "four"],
    ],
)
def test_article_analysis_requires_exactly_three_key_points(key_points):
    with pytest.raises(ValidationError):
        ArticleAnalysis(**_make_analysis_data(key_points=key_points))


def test_article_analysis_requires_summary():
    data = _make_analysis_data()
    del data["summary"]

    with pytest.raises(ValidationError):
        ArticleAnalysis(**data)


def test_analyze_article_calls_openai_with_structured_output(monkeypatch):
    expected = ArticleAnalysis(**_make_analysis_data())
    calls = []

    def fake_parse(**kwargs):
        calls.append(kwargs)

        return SimpleNamespace(output_parsed=expected)

    monkeypatch.setattr(
        ai_client.client,
        "responses",
        SimpleNamespace(parse=fake_parse),
    )

    result = analyze_article("my prompt")

    assert result is expected
    assert calls == [
        {
            "model": ai_client.MODEL,
            "input": "my prompt",
            "text_format": ArticleAnalysis,
            "reasoning": {"effort": "low"},
        }
    ]


def test_analyze_article_propagates_openai_errors(monkeypatch):
    def fake_parse(**kwargs):
        raise RuntimeError("OpenAI unavailable")

    monkeypatch.setattr(
        ai_client.client,
        "responses",
        SimpleNamespace(parse=fake_parse),
    )

    with pytest.raises(RuntimeError, match="OpenAI unavailable"):
        analyze_article("my prompt")


def test_translate_title_returns_the_translated_headline(monkeypatch):
    calls = []

    def fake_parse(**kwargs):
        calls.append(kwargs)

        return SimpleNamespace(
            output_parsed=TitleTranslation(title="  Chrome gets a fix  ")
        )

    monkeypatch.setattr(
        ai_client.client,
        "responses",
        SimpleNamespace(parse=fake_parse),
    )

    assert translate_title("Chrome ganha correção") == "Chrome gets a fix"
    assert calls[0]["text_format"] is TitleTranslation
    assert calls[0]["model"] == ai_client.MODEL
    assert calls[0]["reasoning"] == {"effort": "none"}
    assert "Chrome ganha correção" in calls[0]["input"]
