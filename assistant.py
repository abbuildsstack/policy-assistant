import re
import requests
from retrieve import build_index, retrieve, OLLAMA_URL

CHAT_MODEL = "llama3.2:3b"
THRESHOLD = 0.595
REFUSAL = "I can't find that in the company policy documents."

def build_prompt(question, results):
    parts = []
    for number, (score, chunk) in enumerate(results, start=1):
        parts.append(f"[{number}] (from {chunk['source']})\n{chunk['text']}")
    context = "\n\n".join(parts)
    return f"""You answer employee questions using ONLY the policy excerpts below.

Rules:
- Use only facts stated in the excerpts. Never use outside knowledge.
- After each fact, cite the excerpt number in square brackets, like [1].
- If a question has several parts, answer each part using the excerpts.
- If the excerpts do not contain the answer, reply exactly: {REFUSAL}

Excerpts:
{context}

Question: {question}
Answer:"""

def generate(prompt):
    response = requests.post(
        OLLAMA_URL + "/api/chat",
        json={
            "model": CHAT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0},
        },
    )
    response.raise_for_status()
    return response.json()["message"]["content"]

def ask(question, index):
    results = retrieve(question, index, k=5)
    best_score = results[0][0]

    if best_score < THRESHOLD:
        return {"answer": REFUSAL, "sources": [], "best_score": best_score}

    answer = generate(build_prompt(question, results))

    if REFUSAL in answer:
        sources = []
    else:
        cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
        sources = [
            {"source": chunk["source"], "section": chunk["section"]}
            for number, (score, chunk) in enumerate(results, start=1)
            if number in cited
        ]
        if not sources:
            top_chunk = results[0][1]
            sources = [{"source": top_chunk["source"], "section": top_chunk["section"]}]

    return {"answer": answer, "sources": sources, "best_score": best_score}

if __name__ == "__main__":
    from questions import QUESTIONS

    index = build_index()
    for i in [0, 3, 10, 12]:
        result = ask(QUESTIONS[i], index)
        print(f"\nQ{i + 1}: {QUESTIONS[i]}")
        print("ANSWER:", result["answer"])
        print("SOURCES:", result["sources"])
        print("BEST SCORE:", round(result["best_score"], 3))