"""Small web demo for Ask My Docs. Uses only the Python standard library.

Start it with:
    python -m ask_my_docs.web --docs docs --host 127.0.0.1 --port 8000

Routes:
    GET  /          one-page demo
    GET  /health    {"status": "ok"}
    POST /api/ask   {"question": "...", "mode": "hybrid"} -> answer, sources, top results
"""

import argparse
import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .answer import answer
from .chunker import chunk_documents, read_documents
from .page import PAGE
from .search import MODES, make_searcher

MAX_QUESTION_CHARS = 300
MAX_BODY_BYTES = 4000


class AskApp:
    """Search the documents and answer a question. No API key is needed."""

    def __init__(self, docs_dir="docs"):
        self.chunks = chunk_documents(read_documents(docs_dir))
        if not self.chunks:
            raise ValueError(f"No .md or .txt files found in {docs_dir!r}.")
        self.searchers = {mode: make_searcher(mode, self.chunks) for mode in MODES}
        self.document_count = len({chunk.source for chunk in self.chunks})

    def ask(self, question, mode="hybrid", top_k=3):
        question = " ".join(str(question or "").split())
        if not question:
            raise ValueError("Write a question first.")
        if len(question) > MAX_QUESTION_CHARS:
            raise ValueError(f"Keep the question under {MAX_QUESTION_CHARS} characters.")
        if mode not in self.searchers:
            raise ValueError("Unknown mode. Choose one of: " + ", ".join(MODES) + ".")
        results = self.searchers[mode].search(question, top_k=top_k)
        result = answer(question, results, use_llm=False)
        return {
            "question": question,
            "mode": mode,
            "answer": result.text,
            "sources": list(result.sources),
            "results": [
                {
                    "source": item.chunk.source,
                    "text": item.chunk.text,
                    "score": round(item.score, 4),
                }
                for item in result.results
            ],
        }


def make_handler(app):
    """Build the request handler class for one AskApp instance."""

    class Handler(BaseHTTPRequestHandler):
        server_version = "AskMyDocs"

        def _send(self, status, body, content_type):
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, status, payload):
            self._send(status, json.dumps(payload), "application/json; charset=utf-8")

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == "/":
                self._send(HTTPStatus.OK, PAGE, "text/html; charset=utf-8")
            elif path == "/health":
                self._json(HTTPStatus.OK, {"status": "ok"})
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

        def do_POST(self):
            path = self.path.split("?", 1)[0]
            if path != "/api/ask":
                self._json(HTTPStatus.NOT_FOUND, {"error": "Not found."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = 0
            if length <= 0 or length > MAX_BODY_BYTES:
                self._json(HTTPStatus.BAD_REQUEST, {"error": "Send a small JSON body."})
                return
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError
            except (UnicodeDecodeError, ValueError):
                self._json(HTTPStatus.BAD_REQUEST, {"error": "Body must be JSON."})
                return
            try:
                result = app.ask(payload.get("question"), payload.get("mode", "hybrid"))
            except ValueError as error:
                self._json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
                return
            self._json(HTTPStatus.OK, result)

        def log_message(self, format, *args):
            if os.environ.get("ASK_MY_DOCS_QUIET"):
                return
            super().log_message(format, *args)

    return Handler


def create_server(docs_dir="docs", host="127.0.0.1", port=8000):
    """Return a server that is ready to serve. Tests use port 0."""
    app = AskApp(docs_dir=docs_dir)
    return ThreadingHTTPServer((host, port), make_handler(app))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ask-my-docs-web",
        description="Serve the Ask My Docs web demo.",
    )
    parser.add_argument("--docs", default="docs", help="folder with .md and .txt files")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    args = parser.parse_args(argv)
    try:
        server = create_server(docs_dir=args.docs, host=args.host, port=args.port)
    except (FileNotFoundError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
    host, port = server.server_address
    print(f"Ask My Docs is at http://{host}:{port}/ (docs: {args.docs})", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
