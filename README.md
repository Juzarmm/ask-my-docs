# Ask My Docs

Ask questions about your own documents. Every answer shows the file it came from, and the quality of the search is measured with an eval set, not guessed.

- Live demo: https://ask-my-docs-mkwp.onrender.com
- Code: https://github.com/Juzarmm/ask-my-docs

No API key and no third-party packages are needed. It runs on Python 3.10 or newer with the standard library only, and the web demo uses the same standard library.

> The live demo runs on a free Render plan. A free cron-job.org schedule and a GitHub Actions job ping it every 10 minutes from 08:03 to 14:53 UTC, so it is usually awake in that window. Outside that window it sleeps after 15 minutes without use, and the first load can take about 50 seconds.

```text
$ python -m ask_my_docs ask "What is the difference between an inner join and a left join?"
An inner join returns only the rows that match in both tables. [1] A left join returns all
rows from the left table and fills `NULL` where the right table has no match. [1]

Sources:
  - 05-sql-basics.md
```

## Results

The repo has 58 questions with a known source file (`evals/questions.jsonl`) and 8 sample documents (`docs/`). For each search method the eval checks two things: **top-1** (the right file is ranked first) and **top-3** (the right file is in the first 3 results).

```text
$ python -m ask_my_docs evaluate
58 questions, top-k = 3

Mode          Top-1    Top-3
keyword     100.0%   100.0%
vector       94.8%   100.0%
hybrid       96.6%   100.0%
```

What the numbers say:

- **Keyword search (BM25) is the strongest baseline here.** The questions use words that also appear in the documents, so exact word matching works very well.
- **Vector search (TF-IDF) makes 3 top-1 mistakes, but top-3 is still 100%.** The misses are word collisions: "API keys" pulls toward the SQL doc about primary keys, and "ACID mean" pulls toward the HTTP doc that uses "means" many times.
- **Hybrid is between the two.** I did not tune its weight on this eval set, because that would fit the test, not improve the search.

## How it works

Documents are split into chunks of at most 60 words, with 15 words of overlap. Each chunk gets a score from one of three methods, the top 3 chunks are kept, and the answer is the one or two sentences that share the most words with the question, with a citation number.

| Mode | How it ranks chunks | Good at | Weak at |
| --- | --- | --- | --- |
| `keyword` | BM25: rare query words count more, long chunks are damped | Exact terms, names, numbers | Paraphrases |
| `vector` | TF-IDF word vectors, cosine similarity | Texts with the same words in a different order | Synonyms, word collisions |
| `hybrid` | 0.5 × scaled BM25 + 0.5 × scaled cosine | Cases where one method alone has no match | Still only knows words, not meaning |

## Quick start

The tool uses only the Python standard library, so you do not need to install anything. You need Python 3.10 or newer.

```bash
git clone https://github.com/Juzarmm/ask-my-docs.git
cd ask-my-docs

# Ask a question about the sample docs
python -m ask_my_docs ask "Why should you not commit the .venv folder?"

# Compare the three search methods
python -m ask_my_docs evaluate

# Open the web demo at http://127.0.0.1:8000
python -m ask_my_docs.web
```

### Web demo

The page is one file of HTML and one small server, both from the standard library. It has a question box, a choice of the three search methods, the answer with citations, the source files, and the top 3 chunks with their scores.

```bash
python -m ask_my_docs.web --docs docs --host 127.0.0.1 --port 8000
```

| Route | What it does |
| --- | --- |
| `GET /` | The demo page |
| `GET /health` | `{"status": "ok"}` |
| `POST /api/ask` | Body `{"question": "...", "mode": "hybrid"}`. Returns the answer, the sources, and the top results |

### Run the tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The same two steps run in GitHub Actions on every push (`.github/workflows/tests.yml`).

## More

- [Use your own documents, answers from a language model, project layout, roadmap](docs/USAGE.md)

## License

MIT. See [LICENSE](LICENSE).
