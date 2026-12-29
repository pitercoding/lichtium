from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import database
from api import app
from database import get_articles_without_analysis
from schemas import ArticleResponse

client = TestClient(app)


def test_get_articles():
    response = client.get("/articles")

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data
    assert "limit" in data
    assert "offset" in data

    assert isinstance(data["items"], list)
    assert isinstance(data["total"], int)
    assert isinstance(data["limit"], int)
    assert isinstance(data["offset"], int)

    if data["items"]:
        article = data["items"][0]

        assert "id" in article
        assert "title" in article
        assert "url" in article
        assert "published_at" in article
        assert "ai_summary" in article
        assert "key_points" in article
        assert "category" in article

        assert isinstance(article["id"], int)
        assert isinstance(article["title"], str)
        assert isinstance(article["url"], str)
        assert isinstance(article["published_at"], str)

        assert article["ai_summary"] is None or isinstance(
            article["ai_summary"],
            str,
        )

        assert article["key_points"] is None or isinstance(
            article["key_points"],
            list,
        )

        assert article["category"] is None or isinstance(
            article["category"],
            str,
        )


def test_get_articles_with_pagination():
    response = client.get(
        "/articles?limit=2&offset=0",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 2
    assert data["offset"] == 0
    assert len(data["items"]) <= 2


def test_get_articles_with_offset():
    first_response = client.get(
        "/articles?limit=2&offset=0",
    )

    second_response = client.get(
        "/articles?limit=2&offset=2",
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_data = first_response.json()
    second_data = second_response.json()

    assert len(first_data["items"]) <= 2
    assert len(second_data["items"]) <= 2

    if first_data["items"] and second_data["items"]:
        first_ids = [article["id"] for article in first_data["items"]]

        second_ids = [article["id"] for article in second_data["items"]]

        assert first_ids != second_ids


def test_get_articles_with_category():
    response = client.get(
        "/articles?category=AI",
    )

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data

    for article in data["items"]:
        assert article["category"] == "AI"


def test_get_articles_with_search():
    response = client.get(
        "/articles?search=python",
    )

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data

    for article in data["items"]:
        title = article["title"].lower()
        ai_summary = article["ai_summary"].lower()

        assert "python" in title or "python" in ai_summary


def test_get_articles_with_category_and_search():
    response = client.get(
        "/articles?category=AI&search=python",
    )

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert "total" in data

    for article in data["items"]:
        assert article["category"] == "AI"

        title = article["title"].lower()
        ai_summary = article["ai_summary"].lower()

        assert "python" in title or "python" in ai_summary


def test_get_article_by_id():
    articles_response = client.get("/articles")

    assert articles_response.status_code == 200

    articles_data = articles_response.json()

    assert articles_data["items"]

    article_id = articles_data["items"][0]["id"]

    response = client.get(
        f"/articles/{article_id}",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == article_id
    assert "title" in data
    assert "url" in data
    assert "published_at" in data
    assert "ai_summary" in data
    assert "key_points" in data
    assert "category" in data

    assert isinstance(data["id"], int)
    assert isinstance(data["title"], str)
    assert isinstance(data["url"], str)
    assert isinstance(data["published_at"], str)
    assert isinstance(data["ai_summary"], str)


def test_get_article_not_found():
    response = client.get(
        "/articles/999999",
    )

    assert response.status_code == 404


def test_get_categories():
    response = client.get("/categories")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    for category in data:
        assert isinstance(category, str)


def test_get_articles_with_invalid_limit():
    response = client.get(
        "/articles?limit=0",
    )

    assert response.status_code == 422


def test_get_articles_with_limit_too_large():
    response = client.get(
        "/articles?limit=101",
    )

    assert response.status_code == 422


def test_get_articles_with_negative_offset():
    response = client.get(
        "/articles?offset=-1",
    )

    assert response.status_code == 422


def test_get_articles_with_invalid_limit_type():
    response = client.get(
        "/articles?limit=abc",
    )

    assert response.status_code == 422


def test_get_articles_with_invalid_offset_type():
    response = client.get(
        "/articles?offset=abc",
    )

    assert response.status_code == 422


def test_get_articles_with_search_no_results():
    response = client.get(
        "/articles?search=xyznonexistentterm",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0


def test_get_articles_with_category_no_results():
    response = client.get(
        "/articles?category=NonexistentCategory",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0


def test_get_articles_with_default_pagination():
    response = client.get("/articles")

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 20
    assert data["offset"] == 0


def test_get_articles_with_max_limit():
    response = client.get(
        "/articles?limit=100",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["limit"] == 100


PENDING_TITLES = {
    "Security vulnerability found in popular library",
    "Deep dive into python asyncio internals",
}


def test_get_articles_excludes_articles_without_analysis():
    response = client.get("/articles?limit=100")

    assert response.status_code == 200

    data = response.json()

    titles = {article["title"] for article in data["items"]}

    assert data["total"] == 4
    assert len(data["items"]) == 4
    assert titles.isdisjoint(PENDING_TITLES)

    for article in data["items"]:
        assert article["ai_summary"] is not None


def test_get_articles_total_matches_visible_articles_across_pages():
    first = client.get("/articles?limit=2&offset=0").json()
    second = client.get("/articles?limit=2&offset=2").json()
    beyond = client.get("/articles?limit=2&offset=4").json()

    assert first["total"] == second["total"] == beyond["total"] == 4
    assert len(first["items"]) == 2
    assert len(second["items"]) == 2
    assert beyond["items"] == []

    ids = [a["id"] for a in first["items"] + second["items"]]

    assert len(set(ids)) == 4


def test_get_articles_search_does_not_return_pending_articles():
    python_response = client.get("/articles?search=python").json()
    pending_only_response = client.get("/articles?search=asyncio").json()

    assert python_response["total"] == 2
    assert all(
        article["title"] not in PENDING_TITLES
        for article in python_response["items"]
    )

    assert pending_only_response["items"] == []
    assert pending_only_response["total"] == 0


def test_get_articles_category_filter_does_not_return_pending_articles():
    response = client.get("/articles?category=Security").json()

    assert response["items"] == []
    assert response["total"] == 0


def test_get_article_by_id_returns_404_for_pending_article():
    pending = get_articles_without_analysis()[0]

    response = client.get(f"/articles/{pending.id}")

    assert response.status_code == 404


def test_responses_do_not_expose_source_text():
    items = client.get("/articles").json()["items"]
    article = client.get(f"/articles/{items[0]['id']}").json()

    assert items

    for item in [*items, article]:
        assert "content" not in item
        assert "summary" not in item


def test_search_matches_ai_summary():
    data = client.get("/articles?search=natural language").json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == (
        "AI-powered python code generator launches"
    )


def test_search_ignores_rss_summary():
    # "improvements" appears only in the RSS summary of the seed data.
    data = client.get("/articles?search=improvements").json()

    assert data["total"] == 0


def test_published_at_is_returned_with_utc_time_zone():
    items = client.get("/articles").json()["items"]
    article = client.get(f"/articles/{items[0]['id']}").json()

    assert items

    for item in [*items, article]:
        assert item["published_at"].endswith("Z")


@pytest.mark.parametrize(
    "published_at",
    [
        datetime(2024, 1, 2, 1, 30),
        datetime(2024, 1, 2, 1, 30, tzinfo=timezone.utc),
        datetime(2024, 1, 1, 22, 30, tzinfo=timezone(timedelta(hours=-3))),
    ],
)
def test_article_schema_normalizes_published_at_to_utc(published_at):
    article = ArticleResponse(
        id=1,
        display_title="Title",
        title="Title",
        url="https://example.com/article",
        published_at=published_at,
        ai_summary="Summary",
        key_points=None,
        category=None,
    )

    assert article.model_dump(mode="json")["published_at"] == (
        "2024-01-02T01:30:00Z"
    )


def test_health_does_not_query_the_database(monkeypatch):
    monkeypatch.setattr(database, "engine", None)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_documents_article_not_found():
    schema = client.get("/openapi.json").json()
    not_found = schema["paths"]["/articles/{article_id}"]["get"]["responses"]

    assert not_found["404"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorResponse"
    }


def test_openapi_describes_every_operation():
    schema = client.get("/openapi.json").json()
    tags = {tag["name"] for tag in schema["tags"]}

    for path in schema["paths"].values():
        for operation in path.values():
            assert operation["summary"]
            assert operation["description"]
            assert set(operation["tags"]) <= tags

            for parameter in operation.get("parameters", []):
                assert parameter["description"]


@pytest.mark.parametrize("term", ["%", "_"])
def test_search_treats_wildcards_literally(term):
    data = client.get("/articles", params={"search": term}).json()

    assert data["total"] == 0


@pytest.mark.parametrize(
    "url",
    [
        "/articles?offset=99999999999999999999",
        "/articles/99999999999999999999",
    ],
)
def test_numbers_beyond_the_database_range_are_rejected(url):
    assert client.get(url).status_code == 422


def test_title_is_in_english_and_keeps_the_original():
    items = client.get("/articles?limit=100").json()["items"]
    titles = {item["original_title"]: item["title"] for item in items}

    assert titles["New AI model beats benchmarks"] == (
        "Fresh model tops the charts"
    )
    # Without a translation yet, the original title is returned.
    assert titles["Business quarterly report shows growth"] == (
        "Business quarterly report shows growth"
    )


@pytest.mark.parametrize("term", ["tops the charts", "beats benchmarks"])
def test_search_matches_english_and_original_titles(term):
    assert client.get("/articles", params={"search": term}).json()["total"] == 1
