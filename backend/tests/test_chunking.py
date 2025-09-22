from backend.app.services.chunking import chunk_text

def test_chunking_overlap():
    text = "A" * 10000
    chunks = chunk_text(text, max_chars=3000, overlap=400)
    assert len(chunks) > 3
    assert chunks[0][-400:] == chunks[1][:400]
