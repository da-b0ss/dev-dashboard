import os
from pymongo import MongoClient, UpdateOne
from dotenv import load_dotenv

load_dotenv()

_client = None

def get_db():
    global _client
    if _client is None:
        _client = MongoClient(os.getenv("MONGO_URI"))
    return _client["dev_dashboard"]


def upsert_stories(stories):
    """Insert or update stories by URL. Returns number of upserted/modified docs."""
    if not stories:
        return 0
    db = get_db()
    ops = [
        UpdateOne(
            {"url": s["url"], "source": s["source"]},
            {"$set": s},
            upsert=True,
        )
        for s in stories
    ]
    result = db.stories.bulk_write(ops)
    return result.upserted_count + result.modified_count


def get_stories(source, limit=30):
    """Return cached stories for a given source, sorted by score."""
    db = get_db()
    return list(
        db.stories.find({"source": source}, {"_id": 0})
        .sort("score", -1)
        .limit(limit)
    )
