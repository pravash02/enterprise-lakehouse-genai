import pytest
from enterprise_platform.genai.rag import chunk_text, cosine_similarity, top_k

def test_chunk_text_creates_overlapping_chunks():
    chunks = chunk_text("doc-1", "one two three four five six", chunk_size=3, overlap=1)
    assert len(chunks) == 3
    assert chunks[0].text == "one two three"
    assert chunks[1].text == "three four five"

def test_cosine_similarity():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)

def test_top_k_orders_by_similarity():
    result = top_k([1, 0], [("a", [0, 1]), ("b", [1, 0])], k=1)
    assert result[0][0] == "b"

def test_invalid_chunk_parameters_raise():
    with pytest.raises(ValueError):
        chunk_text("doc", "text", chunk_size=2, overlap=2)
