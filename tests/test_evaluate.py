import pytest

from ask_my_docs.chunker import Chunk
from ask_my_docs.evaluate import EvalQuestion, evaluate, load_questions


def test_load_questions_reads_jsonl_and_skips_blank_lines(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text(
        '{"question": "Q1", "source": "a.md"}\n\n{"question": "Q2", "source": "b.md"}\n',
        encoding="utf-8",
    )
    assert load_questions(path) == [EvalQuestion("Q1", "a.md"), EvalQuestion("Q2", "b.md")]


def test_load_questions_reports_bad_lines(tmp_path):
    path = tmp_path / "questions.jsonl"
    path.write_text("{not json}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bad question line"):
        load_questions(path)


def test_evaluate_counts_top1_and_top3_hits():
    chunks = [
        Chunk("a.md", "alpha beta gamma."),
        Chunk("b.md", "delta epsilon zeta."),
    ]
    questions = [
        EvalQuestion("alpha beta", "a.md"),   # rank 1
        EvalQuestion("delta epsilon", "b.md"),  # rank 1
        EvalQuestion("alpha delta", "b.md"),   # rank 2 on a tie
    ]
    report = evaluate(questions, chunks)
    for mode in ("keyword", "vector", "hybrid"):
        assert report[mode]["count"] == 3
        assert report[mode]["top1"] == pytest.approx(2 / 3)
        assert report[mode]["top3"] == pytest.approx(1.0)
