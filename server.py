import os
from flask import Flask, send_from_directory, request, jsonify

app = Flask(__name__, static_folder=".")
rooms = {}

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/sync/<room>", methods=["POST", "GET"])
def sync_room(room):
    data = rooms.setdefault(room, {"players": {}, "shots": []})
    if request.method == "POST":
        body = request.get_json(silent=True) or {}
        pid = body.get("id")
        if pid:
            data["players"][pid] = {
                "x": body.get("x", 80),
                "y": body.get("y", 180),
                "hp": body.get("hp", 100),
            }
        if body.get("shot"):
            data["shots"].append(body["shot"])
            data["shots"] = data["shots"][-20:]
        return jsonify({"ok": True})
    else:
        pid = request.args.get("id", "")
        others = [v for k, v in data["players"].items() if k != pid]
        return jsonify({"peers": others, "shots": data["shots"]})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
