import requests
from load_docs import load_docs
from chunk_policies import chunk_policy

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"

def embed(text):
    response = requests.post(
        OLLAMA_URL + "/api/embed",
        json={"model": EMBED_MODEL, "input": text},
    )
    response.raise_for_status()
    return response.json()["embeddings"][0]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    length_a = sum(x * x for x in a) ** 0.5
    length_b = sum(y * y for y in b) ** 0.5
    return dot / (length_a * length_b)

def build_index():
    chunks = []
    for name, text in load_docs().items():
        chunks.extend(chunk_policy(name, text))
    for chunk in chunks:
        chunk["vector"] = embed(chunk["text"])
    return chunks

def retrieve(question, index, k=4):
    q = embed(question)
    scored = [(cosine(q, chunk["vector"]), chunk) for chunk in index]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]

if __name__ == "__main__":
    from questions import QUESTIONS

    index = build_index()
    print(len(index), "chunks indexed")
    for number, question in enumerate(QUESTIONS, start=1):
        print(f"\nQ{number}: {question}")
        for score, chunk in retrieve(question, index, k=5):
            print(f"  {score:.3f}  {chunk['source']}  |  {chunk['section']}")