from datetime import datetime, timezone
from server.db import add_bookmark, remove_bookmark, get_bookmarks, get_db

SAMPLE = {
    "source": "hackernews",
    "title": "Bookmark Test Story",
    "url": "https://example.com/bookmark-test",
    "score": 99,
    "fetched_at": datetime.now(timezone.utc),
}


def test_add_bookmark():
    add_bookmark(SAMPLE)
    bookmarks = get_bookmarks()
    assert any(b["url"] == SAMPLE["url"] for b in bookmarks)


def test_no_duplicate_bookmarks():
    add_bookmark(SAMPLE)
    add_bookmark(SAMPLE)
    count = get_db().bookmarks.count_documents({"url": SAMPLE["url"]})
    assert count == 1


def test_remove_bookmark():
    add_bookmark(SAMPLE)
    remove_bookmark(SAMPLE["url"])
    bookmarks = get_bookmarks()
    assert not any(b["url"] == SAMPLE["url"] for b in bookmarks)


def teardown_module():
    get_db().bookmarks.delete_many({"url": SAMPLE["url"]})
