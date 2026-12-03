import os
from flask import Flask, send_from_directory
from simple_websocket import Server, ConnectionClosed

app = Flask(__name__, static_folder=".")
rooms = {}

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/ws/<room>")
def ws_room(room):
    ws = Server.accept(request.environ)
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
    except ConnectionClosed:
        pass
    finally:
        conns.discard(ws)
        if not conns:
            rooms.pop(room, None)
    return ""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
