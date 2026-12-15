# Ask My Docs: more details

## Use your own documents

1. Put `.md` or `.txt` files in `docs/` (or pass another folder with `--docs`). Subfolders work too.
2. Ask questions. Sources are shown as paths relative to the docs folder.
3. To measure search quality on your own files, add questions to `evals/questions.jsonl`, one per line:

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

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | (none) | Turns the language model on |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Use another OpenAI-compatible provider |
| `ASK_MY_DOCS_MODEL` | `gpt-4o-mini` | Model name |

The model gets the top chunks as numbered context and is told to cite them. If the key is missing or the request fails, the tool falls back to the local answer. The web demo always uses the local answer, so it needs no key.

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
│   ├── cli.py        # ask / evaluate commands
│   ├── web.py        # small web server (standard library)
│   └── page.py       # the demo page
├── docs/             # sample documents (replace with yours)
├── evals/questions.jsonl
├── tests/            # 36 tests, no network or API key needed
└── .github/workflows/tests.yml
```

## Roadmap

- Add a paraphrase eval set (questions that do not reuse the document words) and show where vector search beats keyword search.
- Add real embeddings as a fourth mode, and compare all modes on the same eval set.
- Add PDF support.
- Let the web demo take an uploaded document instead of the sample folder.
