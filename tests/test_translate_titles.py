from datetime import datetime, timezone

import database
from ai import translate_titles


def _save(url, title, analyzed=True, title_en=None):
    database.save_article(
        {
            "title": title,
            "url": url,
            "summary": "A test summary.",
            "content": "Test content.",
            "published_at": datetime.now(timezone.utc),
            "ai_summary": "Summary." if analyzed else None,
            "title_en": title_en,
        }
    )

    return database.get_article_by_url(url).id


def _title_en(article_id):
    return database.get_article_by_id(article_id).title_en


def test_translates_only_analyzed_articles_without_translation(
    isolated_db, monkeypatch
):
    missing = _save("https://example.com/a", "Título A")
    _save("https://example.com/b", "Título B", title_en="Title B")
    _save("https://example.com/c", "Título C", analyzed=False)

    requested = []

    def fake_translate(title):
        requested.append(title)

        return "Title A"

    monkeypatch.setattr(translate_titles, "translate_title", fake_translate)

    translate_titles.main([])

    assert requested == ["Título A"]
    assert _title_en(missing) == "Title A"


def test_limit_restricts_the_number_of_requests(isolated_db, monkeypatch):
    _save("https://example.com/a", "Um")
    _save("https://example.com/b", "Dois")

    requested = []
    monkeypatch.setattr(
        translate_titles,
        "translate_title",
        lambda title: requested.append(title) or "Translated",
    )

    translate_titles.main(["--limit", "1"])

    assert len(requested) == 1
    assert len(database.get_articles_without_title_translation()) == 1


def test_continues_after_a_failed_translation(isolated_db, monkeypatch):
    failing = _save("https://example.com/a", "Falha")
    working = _save("https://example.com/b", "Funciona")

    def fake_translate(title):
        if title == "Falha":
            raise RuntimeError("OpenAI unavailable")

        return "Works"

    monkeypatch.setattr(translate_titles, "translate_title", fake_translate)

    translate_titles.main([])

    assert _title_en(failing) is None
    assert _title_en(working) == "Works"
