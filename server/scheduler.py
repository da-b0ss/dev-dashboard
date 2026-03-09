import logging
from apscheduler.schedulers.background import BackgroundScheduler
from server.fetchers.hackernews import fetch as fetch_hackernews
from server.db import upsert_stories

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

_scheduler = None


def _job_hackernews(on_update=None):
    log.info("Fetching HackerNews...")
    try:
        stories = fetch_hackernews()
        upsert_stories(stories)
        log.info(f"HackerNews: {len(stories)} stories cached.")
        if on_update:
            on_update("hackernews", stories)
    except Exception as e:
        log.error(f"HackerNews fetch failed: {e}")


def start(interval_minutes=5, on_update=None):
    global _scheduler
    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        _job_hackernews,
        "interval",
        minutes=interval_minutes,
        id="hackernews",
        kwargs={"on_update": on_update},
    )
    _scheduler.start()
    log.info(f"Scheduler started. HackerNews polling every {interval_minutes} min.")
    return _scheduler


def stop():
    if _scheduler:
        _scheduler.shutdown()
        log.info("Scheduler stopped.")
