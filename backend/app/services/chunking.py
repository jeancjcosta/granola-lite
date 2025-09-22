from typing import List

def chunk_text(text: str, max_chars: int = 2000, overlap: int = 400) -> List[str]:
    """
    Approx token-aware chunking using character windows.
    For ~4 chars per token average, 3000 chars ≈ 750 tokens, overlap ≈ 100 tokens.
    """
    if max_chars <= overlap:
        raise ValueError("max_chars must be greater than overlap")
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + max_chars, n)
        chunks.append(text[start:end])
        if end == n:
            break
        start = end - overlap
    return chunks
