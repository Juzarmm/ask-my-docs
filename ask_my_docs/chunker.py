"""Read documents and split them into chunks."""

import re
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_SUFFIXES = {".md", ".txt"}


@dataclass(frozen=True)
class Chunk:
    """A small piece of a document that can be searched and cited."""

    source: str
    text: str


def read_documents(docs_dir):
    """Return (file name, text) pairs for every .md and .txt file in docs_dir."""
    root = Path(docs_dir)
    documents = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            name = path.relative_to(root).as_posix()
            documents.append((name, path.read_text(encoding="utf-8")))
    return documents


def split_sentences(text):
    """Split text into sentences. Every line starts a new sentence."""
    sentences = []
    for line in text.replace("\r\n", "\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        for part in re.split(r"(?<=[.!?])\s+", line):
            part = part.strip()
            if part:
                sentences.append(part)
    return sentences


def chunk_text(text, source, max_words=60, overlap_words=15):
    """Pack sentences into chunks of at most max_words words.

    The last sentences of one chunk appear again at the start of the next
    chunk (up to overlap_words words). This helps when an answer is cut
    between two chunks.
    """
    sentences = split_sentences(text)
    chunks = []
    start = 0
    while start < len(sentences):
        end = start
        words = 0
        while end < len(sentences):
            next_words = len(sentences[end].split())
            if end > start and words + next_words > max_words:
                break
            words += next_words
            end += 1
        chunks.append(Chunk(source=source, text=" ".join(sentences[start:end])))
        if end == len(sentences):
            break
        # Walk back from the end to find where the next chunk starts.
        new_start = end
        kept_words = 0
        while new_start > start + 1:
            overlap_size = len(sentences[new_start - 1].split())
            if kept_words + overlap_size > overlap_words:
                break
            new_start -= 1
            kept_words += overlap_size
        start = new_start
    return chunks


def chunk_documents(documents, max_words=60, overlap_words=15):
    """Turn (file name, text) pairs into a flat list of chunks."""
    chunks = []
    for name, text in documents:
        chunks.extend(
            chunk_text(text, name, max_words=max_words, overlap_words=overlap_words)
        )
    return chunks
