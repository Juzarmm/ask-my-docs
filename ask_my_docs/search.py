"""Three ways to search chunks: keyword, vector, and hybrid."""

import math
from dataclasses import dataclass

from .text import tokenize

MODES = ("keyword", "vector", "hybrid")


@dataclass(frozen=True)
class SearchResult:
    chunk: object  # a Chunk
    score: float


class KeywordSearch:
    """BM25: ranks chunks by how rare the query words are and how often they appear.

    BM25 is the standard keyword search method used by many search engines.
    """

    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks = list(chunks)
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(chunk.text) for chunk in self.chunks]
        self.doc_lengths = [len(tokens) for tokens in self.doc_tokens]
        total = sum(self.doc_lengths)
        self.avg_length = total / len(self.chunks) if self.chunks else 0.0
        # postings[term][chunk_index] = how often the term appears in the chunk
        self.postings = {}
        for index, tokens in enumerate(self.doc_tokens):
            for term in tokens:
                counts = self.postings.setdefault(term, {})
                counts[index] = counts.get(index, 0) + 1
        self.total = len(self.chunks)

    def search(self, query, top_k=5):
        scores = {}
        for term in tokenize(query):
            matching = self.postings.get(term)
            if not matching:
                continue
            df = len(matching)
            idf = math.log(1 + (self.total - df + 0.5) / (df + 0.5))
            for index, tf in matching.items():
                length = self.doc_lengths[index]
                denominator = tf + self.k1 * (
                    1 - self.b + self.b * length / (self.avg_length or 1.0)
                )
                gain = idf * tf * (self.k1 + 1) / denominator
                scores[index] = scores.get(index, 0.0) + gain
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return [SearchResult(self.chunks[index], score) for index, score in ranked[:top_k]]


class VectorSearch:
    """TF-IDF vectors compared with cosine similarity.

    Each chunk becomes a list of word weights. Words that are rare in the
    collection get a high weight. Chunks and queries with the same words
    point in the same direction, so the cosine of the angle is high.
    """

    def __init__(self, chunks):
        self.chunks = list(chunks)
        doc_tokens = [tokenize(chunk.text) for chunk in self.chunks]
        total = len(self.chunks)
        df = {}
        for tokens in doc_tokens:
            for term in set(tokens):
                df[term] = df.get(term, 0) + 1
        self.idf = {term: math.log((total + 1) / (count + 1)) + 1.0 for term, count in df.items()}
        self.vectors = [self._vector(tokens) for tokens in doc_tokens]

    def _vector(self, tokens):
        counts = {}
        for term in tokens:
            if term in self.idf:
                counts[term] = counts.get(term, 0) + 1
        vector = {term: count * self.idf[term] for term, count in counts.items()}
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm == 0:
            return {}
        return {term: value / norm for term, value in vector.items()}

    def search(self, query, top_k=5):
        query_vector = self._vector(tokenize(query))
        if not query_vector:
            return []
        scored = []
        for index, vector in enumerate(self.vectors):
            # Both vectors have length 1, so the dot product is the cosine.
            score = sum(weight * vector.get(term, 0.0) for term, weight in query_vector.items())
            if score > 0:
                scored.append((index, score))
        scored.sort(key=lambda item: (-item[1], item[0]))
        return [SearchResult(self.chunks[index], score) for index, score in scored[:top_k]]


def _scaled(results):
    """Scale scores so that the best result is 1.0."""
    if not results or results[0].score <= 0:
        return {}
    best = results[0].score
    return {result.chunk: result.score / best for result in results}


class HybridSearch:
    """Combine keyword and vector scores. alpha=0.5 gives both methods equal weight."""

    def __init__(self, chunks, alpha=0.5):
        self.chunks = list(chunks)
        self.keyword = KeywordSearch(chunks)
        self.vector = VectorSearch(chunks)
        self.alpha = alpha

    def search(self, query, top_k=5):
        keyword_scores = _scaled(self.keyword.search(query, top_k=len(self.chunks)))
        vector_scores = _scaled(self.vector.search(query, top_k=len(self.chunks)))
        chunks = set(keyword_scores) | set(vector_scores)
        combined = [
            SearchResult(
                chunk,
                (1 - self.alpha) * keyword_scores.get(chunk, 0.0)
                + self.alpha * vector_scores.get(chunk, 0.0),
            )
            for chunk in chunks
        ]
        combined.sort(key=lambda result: (-result.score, result.chunk.source, result.chunk.text))
        return combined[:top_k]


SEARCHERS = {
    "keyword": KeywordSearch,
    "vector": VectorSearch,
    "hybrid": HybridSearch,
}


def make_searcher(mode, chunks):
    """Return a searcher for the given mode name."""
    try:
        searcher_class = SEARCHERS[mode]
    except KeyError:
        raise ValueError(f"Unknown search mode {mode!r}. Choose one of: {', '.join(MODES)}.")
    return searcher_class(chunks)
