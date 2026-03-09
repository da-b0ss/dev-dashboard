import threading
import time
import pytest
from server.app import app, socketio
from server.db import get_stories, upsert_stories
from server.fetchers.hackernews import fetch
from datetime import datetime, timezone


@pytest.fixture(scope="module", autouse=True)
def ensure_data():
    """Make sure there's at least some data in MongoDB before testing."""
    if not get_stories("hackernews"):
        upsert_stories(fetch())


def test_connect_receives_stories():
    """Client should receive cached stories on connect."""
    received = []

    client = socketio.test_client(app)
    assert client.is_connected()

    msgs = client.get_received()
    update_events = [m for m in msgs if m["name"] == "update"]
    assert len(update_events) > 0, "Should receive at least one update event on connect"

    data = update_events[0]["args"][0]
    assert data["source"] == "hackernews"
    assert len(data["data"]) > 0

    client.disconnect()


def test_update_event_schema():
    """Each story in the update event should have required fields."""
    client = socketio.test_client(app)
    msgs = client.get_received()
    stories = msgs[0]["args"][0]["data"]

    required = {"source", "title", "url", "score", "fetched_at"}
    for story in stories:
        assert required.issubset(story.keys()), f"Missing keys: {story}"

    client.disconnect()


def test_broadcast_reaches_client():
    """Calling broadcast_update should push data to connected clients."""
    from server.app import broadcast_update

    client = socketio.test_client(app)
    client.get_received()  # clear connect event

    sample = [{
        "source": "hackernews",
        "title": "Broadcast Test",
        "url": "https://example.com/broadcast",
        "score": 1,
        "fetched_at": datetime.now(timezone.utc),
    }]
    broadcast_update("hackernews", sample)

    msgs = client.get_received()
    assert any(m["name"] == "update" for m in msgs), "Broadcast should deliver update event"
    client.disconnect()
