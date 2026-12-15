"""Command line interface: python -m ask_my_docs ask|evaluate."""

import argparse
import sys

from .answer import answer
from .chunker import chunk_documents, read_documents
from .evaluate import evaluate, load_questions
from .search import MODES, make_searcher

DEFAULT_DOCS = "docs"
DEFAULT_QUESTIONS = "evals/questions.jsonl"


def build_index(docs_dir):
    return chunk_documents(read_documents(docs_dir))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="ask-my-docs",
        description="Ask questions about your own documents. Every answer shows its sources.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    ask_parser = subparsers.add_parser("ask", help="ask one question")
    ask_parser.add_argument("question")
    ask_parser.add_argument("--docs", default=DEFAULT_DOCS, help="folder with .md and .txt files")
    ask_parser.add_argument("--mode", choices=MODES, default="hybrid", help="search method")
    ask_parser.add_argument("--top-k", type=int, default=3, help="how many chunks to search")
    ask_parser.add_argument(
        "--llm",
        action="store_true",
        help="write the answer with a language model (needs OPENAI_API_KEY)",
    )

    eval_parser = subparsers.add_parser("evaluate", help="measure search quality on a question set")
    eval_parser.add_argument("--docs", default=DEFAULT_DOCS, help="folder with .md and .txt files")
    eval_parser.add_argument("--questions", default=DEFAULT_QUESTIONS, help="JSONL file with questions")
    eval_parser.add_argument("--top-k", type=int, default=3, help="how many chunks to search")

    args = parser.parse_args(argv)
    try:
        if args.command == "ask":
            chunks = build_index(args.docs)
            if not chunks:
                print(f"No .md or .txt files found in {args.docs!r}.", file=sys.stderr)
                return 1
            results = make_searcher(args.mode, chunks).search(args.question, top_k=args.top_k)
            result = answer(args.question, results, use_llm=args.llm)
            print(result.text)
            if result.sources:
                print("\nSources:")
                for source in result.sources:
                    print(f"  - {source}")
            return 0

        questions = load_questions(args.questions)
        chunks = build_index(args.docs)
        report = evaluate(questions, chunks, top_k=args.top_k)
        print(f"{len(questions)} questions, top-k = {args.top_k}\n")
        print(f"{'Mode':<10} {'Top-1':>8} {'Top-3':>8}")
        for mode, scores in report.items():
            print(f"{mode:<10} {scores['top1']:>7.1%} {scores['top3']:>8.1%}")
        return 0
    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
