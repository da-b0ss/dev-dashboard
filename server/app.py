import eventlet
eventlet.monkey_patch()

from flask import Flask, send_from_directory
from flask_socketio import SocketIO
from server.db import get_stories, add_bookmark, remove_bookmark, get_bookmarks
from server.scheduler import start as start_scheduler
import os

app = Flask(__name__, static_folder="../frontend")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")


def _serialize(stories):
    out = []
    for s in stories:
        s = dict(s)
        dt = s["fetched_at"]
        # dt may be a datetime object (from fetcher) or already an ISO string (from frontend)
        iso = dt if isinstance(dt, str) else dt.isoformat()
        if iso.endswith("+00:00"):
            iso = iso[:-6] + "Z"
        elif not iso.endswith("Z"):
            iso += "Z"
        s["fetched_at"] = iso
        out.append(s)
    return out


def broadcast_update(source, stories):
    socketio.emit("update", {"source": source, "data": _serialize(stories)})


def _emit_bookmarks():
    socketio.emit("bookmarks_update", {"data": _serialize(get_bookmarks())})


@socketio.on("connect")
def on_connect():
    for source in ("hackernews", "github"):
        stories = get_stories(source)
        if stories:
            socketio.emit("update", {"source": source, "data": _serialize(stories)})
    socketio.emit("bookmarks_update", {"data": _serialize(get_bookmarks())})


@socketio.on("bookmark_add")
def on_bookmark_add(story):
    add_bookmark(story)
    _emit_bookmarks()


@socketio.on("bookmark_remove")
def on_bookmark_remove(data):
    remove_bookmark(data["url"])
    _emit_bookmarks()


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


start_scheduler(interval_minutes=5, on_update=broadcast_update)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
