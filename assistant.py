import re
import requests
from retrieve import build_index, retrieve, OLLAMA_URL

CHAT_MODEL = "llama3.2:3b"
THRESHOLD = 0.595
REFUSAL = "The policy documents do not contain information about this."

def build_prompt(question, results):
    parts = []
    for number, (score, chunk) in enumerate(results, start=1):
        parts.append(f"[{number}] (from {chunk['source']})\n{chunk['text']}")
    context = "\n\n".join(parts)
    return f"""You answer employee questions using ONLY the policy excerpts below.

Rules:
- Answer in at most 3 short sentences.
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
            "keep_alive": "30m",
            "options": {"temperature": 0, "num_predict": 200},
        },
        timeout=50,
    )
    response.raise_for_status()
    data = response.json()
    return data["message"]["content"]

def pick_quote(chunk, answer):
    answer_words = {
        w for w in re.findall(r"\w+", answer.lower()) if len(w) > 3 or w.isdigit()
    }
    best_line = ""
    best_overlap = -1
    for line in chunk["body"].splitlines():
        line = line.strip()
        if not line:
            continue
        line_words = {
            w for w in re.findall(r"\w+", line.lower()) if len(w) > 3 or w.isdigit()
        }
        overlap = len(line_words & answer_words)
        if overlap > best_overlap:
            best_line = line
            best_overlap = overlap
    return best_line

def not_answered(question, best_score):
    return {
        "question": question,
        "answered": False,
        "answer": REFUSAL,
        "citations": [],
        "best_score": best_score,
    }

def ask(question, index):
    results = retrieve(question, index, k=3)
    best_score = results[0][0]

    if best_score < THRESHOLD:
        return not_answered(question, best_score)

    answer = generate(build_prompt(question, results))
    if REFUSAL in answer:
        return not_answered(question, best_score)

    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    chosen = [
        chunk
        for number, (score, chunk) in enumerate(results, start=1)
        if number in cited
    ]
    if not chosen:
        chosen = [results[0][1]]

    citations = [
        {
            "doc_id": chunk["doc_id"],
            "section": chunk["number"],
            "quote": pick_quote(chunk, answer),
        }
        for chunk in chosen
    ]
    return {
        "question": question,
        "answered": True,
        "answer": answer,
        "citations": citations,
        "best_score": best_score,
    }
