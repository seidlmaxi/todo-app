from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson import ObjectId
import os

app = Flask(__name__)
CORS(app)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://mongo:27017/tododb")
client = MongoClient(MONGO_URI)
db = client.tododb
todos = db.todos


def serialize(doc):
    doc["_id"] = str(doc["_id"])
    return doc


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/api/todos", methods=["GET"])
def get_todos():
    result = [serialize(t) for t in todos.find()]
    return jsonify(result), 200


@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "title is required"}), 400
    new_todo = {"title": data["title"], "done": False}
    inserted = todos.insert_one(new_todo)
    new_todo["_id"] = str(inserted.inserted_id)
    return jsonify(new_todo), 201


@app.route("/api/todos/<todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json()
    todos.update_one({"_id": ObjectId(todo_id)}, {"$set": {"done": data.get("done", False)}})
    updated = todos.find_one({"_id": ObjectId(todo_id)})
    return jsonify(serialize(updated)), 200


@app.route("/api/todos/<todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    todos.delete_one({"_id": ObjectId(todo_id)})
    return jsonify({"deleted": todo_id}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
