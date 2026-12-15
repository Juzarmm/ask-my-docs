"""Build an answer from the best search results."""

from dataclasses import dataclass

from .chunker import split_sentences
from .text import tokenize

NOT_FOUND = "I could not find anything about that in the documents."


@dataclass(frozen=True)
class Answer:
    text: str
    sources: tuple  # unique file names, in the order they are cited
    results: tuple  # the SearchResult objects the answer is based on


def extract_answer(question, results, max_sentences=2):
    """Pick the sentences that share the most words with the question.

    Every chosen sentence gets a citation number, for example "Commit [1]".
    """
    query_terms = set(tokenize(question))
    scored = []
    for rank, result in enumerate(results, start=1):
        for sentence in split_sentences(result.chunk.text):
            hits = len(query_terms & set(tokenize(sentence)))
            if hits:
                scored.append((hits, sentence, rank))
    # Most shared words first. On a tie, the better ranked chunk wins.
    scored.sort(key=lambda item: (-item[0], item[2]))
    chosen = sorted(scored[:max_sentences], key=lambda item: item[2])
    if not chosen:
        return NOT_FOUND, ()
    text = " ".join(f"{sentence} [{rank}]" for _, sentence, rank in chosen)
    sources = tuple(dict.fromkeys(results[rank - 1].chunk.source for _, _, rank in chosen))
    return text, sources


def answer(question, results, use_llm=False):
    """Turn search results into an Answer.

    Without use_llm, the answer is built from the sentences of your documents.
    With use_llm, a language model writes the answer. If no API key is set,
    the extractive answer is used instead.
    """
    results = tuple(results)
    if not results:
        return Answer(NOT_FOUND, (), ())
    if use_llm:
        from . import llm

        text = llm.generate(question, results)
        if text:
            sources = tuple(dict.fromkeys(result.chunk.source for result in results))
            return Answer(text, sources, results)
    text, sources = extract_answer(question, results)
    return Answer(text, sources, results)
