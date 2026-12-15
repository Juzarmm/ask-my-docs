from ask_my_docs.chunker import chunk_documents, chunk_text, read_documents, split_sentences


def test_split_sentences_handles_newlines_and_punctuation():
    text = "First one. Second one!\n\nThird one?"
    assert split_sentences(text) == ["First one.", "Second one!", "Third one?"]


def test_chunk_text_keeps_every_sentence_and_respects_max_words():
    sentences = [f"Sentence number {i} has five words." for i in range(1, 9)]
    chunks = chunk_text(" ".join(sentences), "demo.md", max_words=12, overlap_words=0)
    assert chunks
    joined = " ".join(chunk.text for chunk in chunks)
    for sentence in sentences:
        assert sentence in joined
    for chunk in chunks:
        assert len(chunk.text.split()) <= 12
        assert chunk.source == "demo.md"


def test_chunk_text_overlaps_neighbouring_chunks():
    sentences = [f"S{i} alpha beta gamma." for i in range(4)]
    chunks = chunk_text(" ".join(sentences), "demo.md", max_words=8, overlap_words=4)
    assert [chunk.text for chunk in chunks] == [
        "S0 alpha beta gamma. S1 alpha beta gamma.",
        "S1 alpha beta gamma. S2 alpha beta gamma.",
        "S2 alpha beta gamma. S3 alpha beta gamma.",
    ]


def test_long_sentence_is_kept_in_one_chunk():
    text = " ".join(["word"] * 20) + " end."
    chunks = chunk_text(text, "demo.md", max_words=5, overlap_words=2)
    assert len(chunks) == 1
    assert chunks[0].text.startswith("word")


def test_chunk_text_handles_empty_text():
    assert chunk_text("", "demo.md") == []


def test_read_documents_reads_markdown_and_text_only(tmp_path):
    (tmp_path / "a.md").write_text("# A\n\nHello.", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("World.", encoding="utf-8")
    (tmp_path / "skip.json").write_text("{}", encoding="utf-8")
    documents = read_documents(tmp_path)
    assert [name for name, _ in documents] == ["a.md", "sub/b.txt"]


def test_chunk_documents_uses_the_file_name_as_source(tmp_path):
    (tmp_path / "note.md").write_text("One. Two.", encoding="utf-8")
    chunks = chunk_documents(read_documents(tmp_path))
    assert [chunk.source for chunk in chunks] == ["note.md"]
