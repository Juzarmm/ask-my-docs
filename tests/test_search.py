import pytest

from ask_my_docs.chunker import Chunk
from ask_my_docs.search import HybridSearch, KeywordSearch, VectorSearch, make_searcher
from ask_my_docs.text import tokenize

CHUNKS = [
    Chunk("git.md", "A commit saves a snapshot of the project. A branch is a moving pointer."),
    Chunk("http.md", "A GET request asks for a resource. Status code 404 means not found."),
    Chunk("sql.md", "An index speeds up SELECT queries. A transaction groups statements."),
]


def test_tokenize_lowercases_and_drops_common_words():
    assert tokenize("The QUICK, brown fox!") == ["quick", "brown", "fox"]


def test_tokenize_matches_singular_and_plural():
    assert tokenize("commits") == tokenize("commit")
    assert tokenize("https") == ["https"]


def test_keyword_search_finds_rare_word_first():
    results = KeywordSearch(CHUNKS).search("status code 404")
    assert results[0].chunk.source == "http.md"
    assert results[0].score > 0


def test_keyword_search_returns_empty_for_unknown_words():
    assert KeywordSearch(CHUNKS).search("zebra") == []
    assert KeywordSearch(CHUNKS).search("") == []


def test_vector_search_ignores_word_order():
    results = VectorSearch(CHUNKS).search("pointer moving branch")
    assert results[0].chunk.source == "git.md"
    assert 0 < results[0].score < 1.0


def test_vector_search_gives_one_for_the_same_text():
    results = VectorSearch(CHUNKS).search(CHUNKS[2].text)
    assert results[0].chunk.source == "sql.md"
    assert results[0].score == pytest.approx(1.0)


def test_vector_search_returns_nothing_without_shared_words():
    assert VectorSearch(CHUNKS).search("elephant") == []


def test_hybrid_search_ranks_best_result_first():
    results = HybridSearch(CHUNKS).search("index transaction", top_k=3)
    assert results[0].chunk.source == "sql.md"
    scores = [result.score for result in results]
    assert scores == sorted(scores, reverse=True)


def test_make_searcher_rejects_unknown_mode():
    with pytest.raises(ValueError, match="Unknown search mode"):
        make_searcher("magic", CHUNKS)
