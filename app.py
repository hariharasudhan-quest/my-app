import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory note store: {id: {id, title, content, created_at, updated_at}}
notes: dict = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@app.post("/notes")
def create_note():
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "title is required and must be a non-empty string"}), 400
    if not isinstance(content, str):
        return jsonify({"error": "content is required and must be a string"}), 400

    note_id = str(uuid.uuid4())
    now = _now_iso()
    note = {
        "id": note_id,
        "title": title,
        "content": content,
        "created_at": now,
        "updated_at": now,
    }
    notes[note_id] = note
    return jsonify(note), 201


@app.get("/notes")
def list_notes():
    return jsonify(list(notes.values())), 200


@app.get("/notes/<note_id>")
def get_note(note_id):
    note = notes.get(note_id)
    if note is None:
        return jsonify({"error": "note not found"}), 404
    return jsonify(note), 200


@app.put("/notes/<note_id>")
def update_note(note_id):
    note = notes.get(note_id)
    if note is None:
        return jsonify({"error": "note not found"}), 404

    data = request.get_json(silent=True) or {}
    title = data.get("title")
    content = data.get("content")

    if title is not None:
        if not isinstance(title, str) or not title.strip():
            return jsonify({"error": "title must be a non-empty string"}), 400
        note["title"] = title

    if content is not None:
        if not isinstance(content, str):
            return jsonify({"error": "content must be a string"}), 400
        note["content"] = content

    if title is None and content is None:
        return jsonify({"error": "at least one of title or content must be provided"}), 400

    note["updated_at"] = _now_iso()
    return jsonify(note), 200


@app.delete("/notes/<note_id>")
def delete_note(note_id):
    if note_id not in notes:
        return jsonify({"error": "note not found"}), 404
    del notes[note_id]
    return "", 204


@app.errorhandler(404)
def not_found(_e):
    return jsonify({"error": "resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(_e):
    return jsonify({"error": "method not allowed"}), 405


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)