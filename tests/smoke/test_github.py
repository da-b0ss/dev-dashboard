from server.fetchers.github import fetch


def test_fetch_returns_repos():
    repos = fetch()
    assert len(repos) > 0


def test_repo_schema():
    repos = fetch()
    required = {"source", "title", "url", "score", "description", "language", "stars_today", "fetched_at"}
    for r in repos:
        assert required.issubset(r.keys()), f"Missing keys: {r}"
        assert r["source"] == "github"
        assert isinstance(r["title"], str) and r["title"]
        assert isinstance(r["score"], int)


def test_fetch_limit():
    repos = fetch()
    assert len(repos) <= 30
