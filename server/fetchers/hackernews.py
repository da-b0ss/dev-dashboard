import requests
from datetime import datetime, timezone

HN_TOP_STORIES = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM = "https://hacker-news.firebaseio.com/v0/item/{}.json"
FETCH_LIMIT = 30


def fetch():
    ids = requests.get(HN_TOP_STORIES, timeout=10).json()[:FETCH_LIMIT]
    stories = []
    for story_id in ids:
        item = requests.get(HN_ITEM.format(story_id), timeout=10).json()
        if not item or item.get("type") != "story":
            continue
        stories.append({
            "source": "hackernews",
            "title": item.get("title", ""),
            "url": item.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
            "score": item.get("score", 0),
            "fetched_at": datetime.now(timezone.utc),
        })
    return stories


if __name__ == "__main__":
    stories = fetch()
    for s in stories:
        print(f"[{s['score']:>4}] {s['title']}")
        print(f"       {s['url']}")
    print(f"\nFetched {len(stories)} stories.")
