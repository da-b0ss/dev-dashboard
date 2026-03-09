import eventlet
eventlet.monkey_patch()

from flask import Flask, send_from_directory
from flask_socketio import SocketIO
from server.db import get_stories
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
        # Ensure UTC ISO string with Z suffix so browsers parse it correctly
        iso = dt.isoformat()
        if iso.endswith("+00:00"):
            iso = iso[:-6] + "Z"
        elif not iso.endswith("Z"):
            iso += "Z"
        s["fetched_at"] = iso
        out.append(s)
    return out


def broadcast_update(source, stories):
    socketio.emit("update", {"source": source, "data": _serialize(stories)})


@socketio.on("connect")
def on_connect():
    stories = get_stories("hackernews")
    serializable = _serialize(stories)
    socketio.emit("update", {"source": "hackernews", "data": serializable})


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    start_scheduler(interval_minutes=5, on_update=broadcast_update)
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)
