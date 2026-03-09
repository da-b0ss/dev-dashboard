from server.fetchers.hackernews import fetch


def test_fetch_returns_stories():
    stories = fetch()
    assert len(stories) > 0, "Should return at least one story"


def test_story_schema():
    stories = fetch()
    required_keys = {"source", "title", "url", "score", "fetched_at"}
    for story in stories:
        assert required_keys.issubset(story.keys()), f"Missing keys in: {story}"
        assert story["source"] == "hackernews"
        assert isinstance(story["title"], str) and story["title"]
        assert isinstance(story["url"], str) and story["url"]
        assert isinstance(story["score"], int)


def test_fetch_limit():
    stories = fetch()
    assert len(stories) <= 30, "Should not exceed 30 stories"
