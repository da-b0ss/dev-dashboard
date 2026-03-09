from gtrending import fetch_repos
from datetime import datetime, timezone

FETCH_LIMIT = 30


def fetch():
    repos = fetch_repos(language="", since="daily")
    stories = []
    for repo in repos[:FETCH_LIMIT]:
        stories.append({
            "source": "github",
            "title": repo.get("full_name") or repo.get("name", ""),
            "url": repo.get("url") or f"https://github.com/{repo.get('full_name', '')}",
            "score": repo.get("stars", 0),
            "description": repo.get("description") or "",
            "language": repo.get("language") or "",
            "stars_today": repo.get("currentPeriodStars", 0),
            "fetched_at": datetime.now(timezone.utc),
        })
    return stories


if __name__ == "__main__":
    repos = fetch()
    for r in repos:
        lang = f"[{r['language']}]" if r["language"] else ""
        print(f"[{r['score']:>6}★] {r['title']} {lang}")
        print(f"         +{r['stars_today']} today — {r['description'][:80]}")
    print(f"\nFetched {len(repos)} repos.")
