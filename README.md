# Company Policy Q&A Assistant

A small service that answers employee questions using only the 10 company policy documents in `policies/`. Every answer cites the document and section it relies on. If the documents do not cover the question, it refuses. The policies are fictional (Kestrel Nova Ltd).

## Setup

You need Python 3 and [Ollama](https://ollama.com) installed. No API keys or accounts are needed, because everything runs locally.

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text

python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash. On Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python app.py
```

Ollama must be running (the desktop app or `ollama serve`). On start, the service embeds all policy sections, then loads both models. Wait for the line `model loaded`. The service listens on port 8000. To change it, set the `PORT` environment variable (see `.env.example`). No secrets are used anywhere.

## API

- `GET /health` returns `{"status":"ok"}`.
- `POST /ask` takes `{"question": "..."}` and returns `{"question", "answered", "answer", "citations": [{"doc_id", "section", "quote"}]}`.
- A missing, empty, non-string or over-1000-character question returns 422 with `{"error": "..."}`. An internal failure returns 500 with `{"error": "..."}`.

```bash
curl -s -X POST http://localhost:8000/ask -H "Content-Type: application/json" -d '{"question": "How many days of paternity leave do I get?"}'
```

## Models

- Chat model: `llama3.2:3b` via Ollama, temperature 0, answer length capped.
- Embedding model: `nomic-embed-text` via Ollama (768-dimension vectors).

## Design choices

- **Splitting the documents:** one chunk per `##` section, 48 chunks in total. Each policy is already organised in short numbered sections, so a section holds one rule, and the section number is exactly what the API needs for the citation. The document title and section heading are added to the chunk text so the embedding knows what it is about. Text before the first `##` (a version line) is not indexed.
- **Embedding and search:** every chunk is embedded once at start-up and kept in memory (no vector database). The question is embedded with the same model, and chunks are ranked by cosine similarity.
- **Chunks retrieved:** the top 3. With 5 chunks, requests on my 8 GB CPU-only laptop took 38-64 s and the first question went over 60 s, so I reduced it to 3. The cost is that a relevant chunk ranked 4th or 5th is lost (this happened with Q11). The machine was also running slowly at that time, so how much `k` really mattered is not proven.
- **How refusal works (two layers):** (1) if the best similarity score is below 0.595, the code refuses without calling the model. (2) The prompt tells the model to reply with exactly the refusal sentence if the excerpts do not contain the answer, and the code then returns `answered: false` with no citations. The threshold sits between the lowest top score of an answerable question (0.612) and the highest top score of an unanswerable one (0.580). I chose it using these same 15 questions, so it is not tested on other questions.
- **Citations:** the model is told to cite excerpts as `[1]`, `[2]`. The code maps those numbers to the real chunks and copies a real line from that section as the quote, so quotes are never invented by the model. If the model gives no number, the top chunk is cited. A correct quote does not guarantee a correct answer (see Q10 and Q11).

## Evaluation

With the service running:

```bash
python evaluate.py        # asks the 15 questions in test_questions.csv, writes results.csv
python judge.py           # fills outcome and notes columns (my judgements, checked by hand against the policy files)
python check_quotes.py    # optional: checks that every returned quote appears in its policy file
```

Note: `evaluate.py` overwrites `results.csv`, so run `judge.py` after it. The notes in `judge.py` were written for the run saved in `results.csv`, and answers can differ between runs even at temperature 0.

## Known limitations

- The small model sometimes misreads numbers or adds a conclusion the text does not support (Q10, Q11). I think this is a limit of the 3B model, but I did not test other models.
- Speed: on my 8 GB, CPU-only laptop, the final evaluation run took 4-46 s per question (refusals about 4 s, answered questions 11-46 s), and every request finished under 60 s. In earlier runs on the same laptop, some requests took 50-64 s and one failed with a 500 because the model call timed out. A slower machine may exceed 60 s, and a machine with a GPU should be much faster. Most of the time goes into the model reading the retrieved excerpts.
- The refusal threshold was tuned on the test questions.
- Answers can vary between runs.
- The service uses Flask's development server.

## Improvements I would try next

- Shorter prompts or a smaller `k` to cut reading time, and a faster machine or GPU.
- Re-rank retrieved chunks, so that approval rules like 05#3 are not lost for combined questions.
- Test the refusal threshold on questions that were not used to choose it.
- Check each answer against its cited quote before returning it, to catch answers like Q10.
- Try a larger model.
- Use a production server instead of Flask's development server.

## AI assistance

I built this with substantial AI assistance: an AI coach supplied most of the code in small pieces, and I typed it, ran it, tested it, and checked every answer against the policy files myself. I am still learning the details of embeddings and retrieval. The causes given for failures in `results.csv` are my hypotheses and I have not tested them.

## Results summary (15 test questions, see `results.csv`)

- Correct answers: 10
- Correct refusals: 3
- Failures: 2 (Q10 incorrect, Q11 incorrect)