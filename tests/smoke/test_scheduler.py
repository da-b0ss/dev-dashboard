import time
from server.scheduler import start, stop
from server.db import get_stories


def test_scheduler_fires_and_caches():
    """Start scheduler with 1-second interval, wait for it to fire, confirm DB updated."""
    scheduler = start(interval_minutes=1/60)  # fires every 1 second
    time.sleep(5)  # wait for at least one run
    stop()

    stories = get_stories("hackernews")
    assert len(stories) > 0, "Scheduler should have populated stories into MongoDB"


def test_scheduler_job_registered():
    scheduler = start(interval_minutes=5)
    jobs = scheduler.get_jobs()
    ids = [j.id for j in jobs]
    stop()
    assert "hackernews" in ids, "hackernews job should be registered"
