from flask import Flask, request, jsonify
from retrieve import build_index
from assistant import ask

app = Flask(__name__)
index = build_index()

@app.post("/ask")
def ask_route():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": 'Send JSON like {"question": "..."}'}), 400

    result = ask(question, index)
    return jsonify({
        "answer": result["answer"],
        "sources": result["sources"],
    })

if __name__ == "__main__":
    app.run(port=5000)