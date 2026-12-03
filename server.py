import os
from flask import Flask, send_from_directory
from flask_sock import Sock

app = Flask(__name__, static_folder=".")
sock = Sock(app)
rooms = {}

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@sock.route("/ws/<room>")
def ws_room(ws, room):
    conns = rooms.setdefault(room, set())
    conns.add(ws)
    try:
        while True:
            msg = ws.receive()
            if msg is None:
                break
            for peer in list(conns):
                if peer is not ws:
                    try:
                        peer.send(msg)
                    except Exception:
                        pass
    finally:
        conns.discard(ws)
        if not conns:
            rooms.pop(room, None)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
