import csv
import re
import requests

def clean(text):
    lines = [re.sub(r"^\s*-\s+", "", line) for line in text.splitlines()]
    text = " ".join(lines).replace("*", "").replace("#", "")
    return re.sub(r"\s+", " ", text).strip()

with open("test_questions.csv", newline="", encoding="utf-8-sig") as f:
    questions = list(csv.DictReader(f))

problems = 0
for item in questions:
    response = requests.post(
        "http://localhost:8000/ask", json={"question": item["question"]}, timeout=70
    )
    data = response.json()
    for c in data.get("citations", []):
        with open(f"policies/{c['doc_id']}.md", encoding="utf-8") as f:
            source = clean(f.read())
        found = clean(c["quote"]) in source
        if not found:
            problems += 1
        print(f"Q{item['id']} {c['doc_id']}#{c['section']} quote found: {found}")
        print("   ", c["quote"])

print("problems:", problems)