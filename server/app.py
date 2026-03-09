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


def broadcast_update(source, stories):
    serializable = []
    for s in stories:
        s = dict(s)
        s["fetched_at"] = s["fetched_at"].isoformat()
        serializable.append(s)
    socketio.emit("update", {"source": source, "data": serializable})


@socketio.on("connect")
def on_connect():
    stories = get_stories("hackernews")
    serializable = []
    for s in stories:
        s = dict(s)
        s["fetched_at"] = s["fetched_at"].isoformat()
        serializable.append(s)
    socketio.emit("update", {"source": "hackernews", "data": serializable})


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    start_scheduler(interval_minutes=5, on_update=broadcast_update)
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)
