from ask_my_docs import llm
from ask_my_docs.answer import NOT_FOUND, answer, extract_answer
from ask_my_docs.chunker import Chunk
from ask_my_docs.search import SearchResult


def make_results():
    return [
        SearchResult(Chunk("http.md", "Status code 404 means not found. GET asks for a resource."), 2.0),
        SearchResult(Chunk("git.md", "A commit saves a snapshot. A branch is a pointer."), 1.0),
    ]


def test_extract_answer_picks_best_sentence_and_cites_it():
    text, sources = extract_answer("What does status code 404 mean?", make_results())
    assert text == "Status code 404 means not found. [1]"
    assert sources == ("http.md",)


def test_extract_answer_says_when_nothing_matches():
    text, sources = extract_answer("zebra", make_results())
    assert text == NOT_FOUND
    assert sources == ()


def test_answer_without_results_is_not_found():
    result = answer("anything", [])
    assert result.text == NOT_FOUND
    assert result.sources == ()
    assert result.results == ()


def test_answer_uses_extractive_mode_by_default(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("the language model must not be called")

    monkeypatch.setattr(llm, "generate", fail)
    result = answer("status code 404", make_results())
    assert result.text == "Status code 404 means not found. [1]"
    assert result.sources == ("http.md",)


def test_answer_falls_back_when_llm_has_no_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = answer("status code 404", make_results(), use_llm=True)
    assert result.text == "Status code 404 means not found. [1]"


def test_llm_messages_include_numbered_context_and_question():
    messages = llm.build_messages("What does 404 mean?", make_results())
    assert messages[0]["role"] == "system"
    assert "[1] (http.md)" in messages[1]["content"]
    assert "[2] (git.md)" in messages[1]["content"]
    assert "Question: What does 404 mean?" in messages[1]["content"]


def test_llm_generate_returns_none_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert llm.generate("question", make_results()) is None
