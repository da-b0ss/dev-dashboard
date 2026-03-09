# Project Spec: Live Developer Dashboard

## What We're Building

A real-time dashboard for developers showing:
- Trending GitHub repositories
- Top HackerNews stories
- Hot Reddit posts from programming subreddits

All panels update live via Socket.IO without page refresh.

---

## MVP: HackerNews Only

Get the full pipeline working with one data source before adding more.

---

### Milestone 1 — Project Setup

**Steps:**
1. Create virtual environment and `requirements.txt`
2. Create `.env.example` with placeholder vars
3. Confirm MongoDB Atlas connection works

**Done when:**
- `python -c "import flask, flask_socketio, pymongo, apscheduler"` runs without error
- A test script can connect to MongoDB Atlas and insert/read a document

---

### Milestone 2 — HackerNews Fetcher

**Steps:**
1. Write `server/fetchers/hackernews.py`
2. Fetches top 30 stories from HackerNews API
3. Returns list of `{ source, title, url, score, fetched_at }` dicts

**Done when:**
- Running the fetcher standalone prints 30 stories to the console
- Smoke check: `pytest tests/smoke/test_hackernews.py` passes

---

### Milestone 3 — MongoDB Caching

**Steps:**
1. Write `server/db.py` — connection + upsert + read functions
2. Fetcher results are saved to MongoDB after each fetch
3. On server start, load cached results from MongoDB (so the page isn't empty)

**Done when:**
- Running fetcher + db script inserts documents into MongoDB Atlas
- Re-running does not duplicate documents (upsert by URL)
- Smoke check: read back from DB and confirm count > 0

---

### Milestone 4 — Scheduler

**Steps:**
1. Write `server/scheduler.py` using APScheduler
2. Runs HackerNews fetcher every 5 minutes
3. Saves results to MongoDB after each run

**Done when:**
- Scheduler runs for 10 minutes and MongoDB shows updated `fetched_at` timestamps
- Smoke check: confirm scheduler job fires without errors in logs

---

### Milestone 5 — Socket.IO Backend

**Steps:**
1. Write `server/app.py` — Flask + Flask-SocketIO setup
2. On client connect: emit cached stories from MongoDB immediately
3. After each scheduler fetch: broadcast updated stories to all clients

**Done when:**
- Connecting via a Socket.IO test client receives a list of stories
- After a forced fetch, connected clients receive the update
- Smoke check: `python tests/smoke/test_socketio.py` confirms emit works

---

### Milestone 6 — Frontend

**Steps:**
1. Create `frontend/index.html` — single file, no framework
2. Connects to Socket.IO server
3. Renders stories as a table: title (linked), score, time
4. Updates table live when new data arrives

**Done when:**
- Opening the page in a browser shows HackerNews stories
- Triggering a manual fetch causes the table to update without refresh
- Smoke check: manual browser test confirming live update works

---

### Milestone 7 — MVP Complete

**Done when all of the above milestones pass and:**
- Server starts cleanly with `python server/app.py`
- Page loads, shows stories, updates every 5 minutes
- No hardcoded secrets anywhere

---

## Phase 2 — Add Reddit

Repeat milestones 2–4 for Reddit (`r/programming`, `r/python`):
- `server/fetchers/reddit.py`
- New MongoDB collection or source field
- New frontend panel

**Done when:** Reddit panel updates live alongside HackerNews panel.

---

## Phase 3 — Add GitHub Trending

Repeat milestones 2–4 for GitHub:
- `server/fetchers/github.py` using GitHub Search API + `gtrending`
- New frontend panel showing repo name, stars, language, description

**Done when:** All three panels update live.

---

## Phase 4 — Bookmarking (stretch)

- User can click to bookmark any story/repo
- Bookmarks stored in MongoDB
- Bookmarks panel shows saved items

---

## Phase 5 — Deployment

- Deploy to Render.com free tier
- Set environment variables in Render dashboard
- Confirm live URL works with all three panels

---

## What We Are Not Building

- User authentication
- AWS or Terraform (Render.com only)
- Any frontend framework (vanilla JS only)
- Paid APIs
