from ask_my_docs.cli import main


def write_demo_docs(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "git.md").write_text(
        "A commit saves a snapshot of the project. Use git push to upload commits.",
        encoding="utf-8",
    )
    (docs / "http.md").write_text(
        "Status code 404 means not found. GET asks for a resource.",
        encoding="utf-8",
    )
    return docs


def test_ask_prints_answer_and_sources(tmp_path, capsys):
    docs = write_demo_docs(tmp_path)
    assert main(["ask", "What does status code 404 mean?", "--docs", str(docs)]) == 0
    out = capsys.readouterr().out
    assert "not found" in out
    assert "http.md" in out


def test_ask_with_missing_docs_folder_returns_error(tmp_path, capsys):
    assert main(["ask", "anything", "--docs", str(tmp_path / "missing")]) == 1
    assert "No .md or .txt files found" in capsys.readouterr().err


def test_evaluate_prints_table(tmp_path, capsys):
    docs = write_demo_docs(tmp_path)
    questions = tmp_path / "questions.jsonl"
    questions.write_text(
        '{"question": "status code 404", "source": "http.md"}\n'
        '{"question": "git push upload commits", "source": "git.md"}\n',
        encoding="utf-8",
    )
    assert main(["evaluate", "--docs", str(docs), "--questions", str(questions)]) == 0
    out = capsys.readouterr().out
    assert "keyword" in out and "vector" in out and "hybrid" in out
    assert "100.0%" in out
