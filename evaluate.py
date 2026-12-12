import csv
import time
import requests

API_URL = "http://localhost:8000/ask"

with open("test_questions.csv", newline="", encoding="utf-8-sig") as f:
    questions = list(csv.DictReader(f))

rows = []
for item in questions:
    start = time.time()
    response = requests.post(API_URL, json={"question": item["question"]}, timeout=70)
    seconds = time.time() - start

    if response.status_code == 200:
        data = response.json()
        citations = ";".join(f"{c['doc_id']}#{c['section']}" for c in data["citations"])
        answered = str(data["answered"]).lower()
        answer = data["answer"]
    else:
        citations = ""
        answered = ""
        answer = f"ERROR {response.status_code}: {response.text}"

    print(f"Q{item['id']}: {seconds:.0f}s  answered={answered}")
    rows.append({
        "id": item["id"],
        "question": item["question"],
        "answered": answered,
        "answer": answer,
        "citations": citations,
        "outcome": "",
        "notes": "",
    })

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f, fieldnames=["id", "question", "answered", "answer", "citations", "outcome", "notes"]
    )
    writer.writeheader()
    writer.writerows(rows)

print("saved results.csv")