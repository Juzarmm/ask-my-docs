"""Measure retrieval quality on a set of questions with known source files."""

import json
from dataclasses import dataclass
from pathlib import Path

from .search import MODES, make_searcher


@dataclass(frozen=True)
class EvalQuestion:
    question: str
    source: str  # the file that contains the answer


def load_questions(path):
    """Read a JSONL file with {"question": ..., "source": ...} lines."""
    questions = []
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
            questions.append(EvalQuestion(question=item["question"], source=item["source"]))
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            raise ValueError(f"{path}:{line_number}: bad question line") from error
    return questions


def evaluate(questions, chunks, modes=MODES, top_k=3):
    """For each mode, report how often the right source is rank 1 and in the top k."""
    questions = list(questions)
    report = {}
    for mode in modes:
        searcher = make_searcher(mode, chunks)
        top1 = 0
        top3 = 0
        for question in questions:
            found = searcher.search(question.question, top_k=top_k)
            if found and found[0].chunk.source == question.source:
                top1 += 1
            if any(result.chunk.source == question.source for result in found[:3]):
                top3 += 1
        total = len(questions)
        report[mode] = {
            "count": total,
            "top1": top1 / total if total else 0.0,
            "top3": top3 / total if top3 or total else 0.0,
        }
    return report
