# Ask My Docs

Ask questions about your own documents. Every answer shows the file it came from, and the quality of the search is measured with an eval set, not guessed.

No API key and no third-party packages are needed. It runs on Python 3.10 or newer with the standard library only.

```text
$ python -m ask_my_docs ask "What is the difference between an inner join and a left join?"
An inner join returns only the rows that match in both tables. [1] A left join returns all
rows from the left table and fills `NULL` where the right table has no match. [1]

Sources:
  - 05-sql-basics.md
```

## Results

The repo includes 58 questions with a known source file (`evals/questions.jsonl`) and 8 sample documents (`docs/`). The eval checks two things for each search method:

- **Top-1**: the file that contains the answer is ranked first.
- **Top-3**: the file that contains the answer is in the first 3 results.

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
- **Hybrid is between the two.** I did not tune its weight on this eval set. That would be fitting the test, not improving the search. The honest next step is a harder eval set with paraphrased questions, then real embeddings.

## How it works

```text
docs/*.md, *.txt
      │  read + split into sentences
      ▼
  chunks (≤ 60 words, 15 words overlap)
      │  build an index for each method
      ├── keyword (BM25)
      ├── vector (TF-IDF + cosine similarity)
      └── hybrid (scaled keyword score + scaled vector score)
      │  take the top 3 chunks
      ▼
  answer: best sentences with [n] citations + source file list
```

| Mode | How it ranks chunks | Good at | Weak at |
| --- | --- | --- | --- |
| `keyword` | BM25: rare query words count more, long chunks are damped | Exact terms, names, numbers | Paraphrases |
| `vector` | TF-IDF word vectors, cosine similarity | Texts with the same words in a different order | Synonyms, word collisions |
| `hybrid` | 0.5 × scaled BM25 + 0.5 × scaled cosine | Cases where one method alone has no match | Still only knows words, not meaning |

Answers are built from your documents: the tool picks the one or two sentences that share the most words with the question and adds a citation number. This needs no API key and gives the same answer every time.

## Quick start

The tool uses only the Python standard library, so you do not need to install anything. You need Python 3.10 or newer.

```bash
git clone https://github.com/Juzarmm/ask-my-docs.git
cd ask-my-docs

# Ask a question about the sample docs
python -m ask_my_docs ask "Why should you not commit the .venv folder?"

# Compare the three search methods
python -m ask_my_docs evaluate
```

### Commands

```bash
python -m ask_my_docs ask "Your question" --docs docs --mode hybrid --top-k 3
python -m ask_my_docs evaluate --docs docs --questions evals/questions.jsonl --top-k 3
```

### Run the tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The same two steps run in GitHub Actions on every push (`.github/workflows/tests.yml`).

## Use your own documents

1. Put `.md` or `.txt` files in `docs/` (or pass another folder with `--docs`). Subfolders work too.
2. Ask questions. Sources are shown as paths relative to the docs folder.
3. Add your own questions to `evals/questions.jsonl`, one per line:

```json
{"question": "Your question?", "source": "your-file.md"}
```

The `source` is the file that contains the answer. Run `evaluate` again to see how well search works on your documents.

## Optional: answers from a language model

By default the answer is built from sentences in your documents. To let a language model write the answer instead, set an OpenAI-compatible API key and add `--llm`:

```bash
export OPENAI_API_KEY="your-key-here"     # do not commit this
python -m ask_my_docs ask "What is a commit?" --llm
```

Optional settings:

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | (none) | Turns the language model on |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Use another OpenAI-compatible provider |
| `ASK_MY_DOCS_MODEL` | `gpt-4o-mini` | Model name |

The model gets the top chunks as numbered context and is told to cite them. If the key is missing or the request fails, the tool falls back to the local answer.

## Project layout

```text
ask-my-docs/
├── ask_my_docs/
│   ├── chunker.py    # read .md/.txt files, split into overlapping chunks
│   ├── text.py       # lowercase, stopwords, simple plural handling
│   ├── search.py     # BM25, TF-IDF cosine, hybrid
│   ├── answer.py     # sentence selection + citations
│   ├── llm.py        # optional language model answers
│   ├── evaluate.py   # top-1 / top-3 scoring on the eval set
│   └── cli.py        # ask / evaluate commands
├── docs/             # sample documents (replace with yours)
├── evals/questions.jsonl
├── tests/            # 29 tests, no network or API key needed
└── .github/workflows/tests.yml
```

## Roadmap

- Add a paraphrase eval set (questions that do not reuse the document words) and show where vector search beats keyword search.
- Add real embeddings as a fourth mode, and compare all modes on the same eval set.
- Add PDF support.
- Add a small web page for the same search.

## License

MIT. See [LICENSE](LICENSE).
