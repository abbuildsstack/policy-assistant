import os

import requests
from flask import Flask, jsonify, request

from assistant import ask, CHAT_MODEL
from retrieve import build_index, embed, OLLAMA_URL

app = Flask(__name__)

print("Building index (embedding all policy sections)...")
index = build_index()
print("Index ready:", len(index), "chunks")


def warmup():
    """Load both models into memory now, so the first real question is not slow."""
    try:
        requests.post(
            OLLAMA_URL + "/api/chat",
            json={
                "model": CHAT_MODEL,
                "messages": [{"role": "user", "content": "hi"}],
                "stream": False,
                "keep_alive": "30m",
                "options": {"num_predict": 1},
            },
            timeout=120,
        )
        embed("warmup")
        print("model loaded")
    except Exception as e:
        print("warmup failed:", e)


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/ask")
def ask_route():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "request body must be JSON with a 'question' field"}), 422

    question = data.get("question")
    if not isinstance(question, str) or not question.strip():
        return jsonify({"error": "'question' is required and must be a non-empty string"}), 422
    if len(question) > 1000:
        return jsonify({"error": "'question' must be at most 1000 characters"}), 422

    try:
        result = ask(question, index)
    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": "internal failure while answering"}), 500

    return jsonify({
        "question": question,
        "answered": result["answered"],
        "answer": result["answer"],
        "citations": result["citations"],
    }), 200


if __name__ == "__main__":
    warmup()
    app.run(port=int(os.environ.get("PORT", 8000)))