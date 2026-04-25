from app.domain.splitter import split_text


def test_split_short_text_returns_one_chunk():
    text = "Hello world."
    chunks = split_text(text, chunk_size=800, chunk_overlap=100)
    assert len(chunks) == 1
    assert chunks[0].text == "Hello world."


def test_split_long_text_into_multiple_chunks():
    text = "Sentence one. " * 200
    chunks = split_text(text, chunk_size=200, chunk_overlap=20)
    assert len(chunks) > 1
    # 每個 chunk 都不超過 chunk_size + overlap
    for c in chunks:
        assert len(c.text) <= 220


def test_chunk_indexes_are_sequential():
    text = "Sentence. " * 100
    chunks = split_text(text, chunk_size=100, chunk_overlap=10)
    for i, c in enumerate(chunks):
        assert c.index == i
