from server.db import get_db, upsert_stories, get_stories
from datetime import datetime, timezone


SAMPLE = [
    {
        "source": "hackernews",
        "title": "Test Story",
        "url": "https://example.com/test",
        "score": 42,
        "fetched_at": datetime.now(timezone.utc),
    }
]


def test_upsert_inserts():
    upsert_stories(SAMPLE)
    results = get_stories("hackernews")
    urls = [r["url"] for r in results]
    assert "https://example.com/test" in urls


def test_upsert_no_duplicates():
    upsert_stories(SAMPLE)
    upsert_stories(SAMPLE)
    db = get_db()
    count = db.stories.count_documents({"url": "https://example.com/test"})
    assert count == 1, f"Expected 1 document, got {count}"


def test_get_stories_returns_results():
    results = get_stories("hackernews")
    assert len(results) > 0


def teardown_module():
    get_db().stories.delete_many({"url": "https://example.com/test"})
