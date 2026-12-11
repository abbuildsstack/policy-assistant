import time
from retrieve import build_index
from assistant import ask
from questions import QUESTIONS

index = build_index()
blocks = []

for number, question in enumerate(QUESTIONS, start=1):
    start = time.time()
    result = ask(question, index)
    seconds = time.time() - start
    sources = ", ".join(
        f"{s['source']} ({s['section']})" for s in result["sources"]
    ) or "none"
    block = (
        f"## Q{number}: {question}\n\n"
        f"**Answer:** {result['answer']}\n\n"
        f"**Sources:** {sources}\n\n"
        f"**Best score:** {result['best_score']:.3f} | **Time:** {seconds:.0f}s\n"
    )
    print(block)
    blocks.append(block)

with open("results.md", "w", encoding="utf-8") as f:
    f.write("\n".join(blocks))