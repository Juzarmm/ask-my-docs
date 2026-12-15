"""Optional: write answers with a language model (OpenAI-compatible API).

Set OPENAI_API_KEY to turn this on. You can also set OPENAI_BASE_URL and
ASK_MY_DOCS_MODEL. If the key is missing or the request fails, the caller
falls back to the extractive answer.
"""

import json
import os
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = (
    "You answer questions using only the numbered context below. "
    "Cite the number of every context block you use, like [1]. "
    "If the context does not contain the answer, say that you do not know."
)


def available():
    return bool(os.environ.get("OPENAI_API_KEY"))


def build_messages(question, results):
    """Build the chat messages sent to the language model."""
    blocks = [
        f"[{number}] ({result.chunk.source}) {result.chunk.text}"
        for number, result in enumerate(results, start=1)
    ]
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Context:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"},
    ]


def generate(question, results, timeout=30):
    """Return an answer from the language model, or None if it is not available."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    base_url = os.environ.get("OPENAI_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    model = os.environ.get("ASK_MY_DOCS_MODEL", DEFAULT_MODEL)
    payload = json.dumps(
        {
            "model": model,
            "messages": build_messages(question, results),
            "temperature": 0,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, OSError, KeyError, IndexError, ValueError, TypeError):
        return None
