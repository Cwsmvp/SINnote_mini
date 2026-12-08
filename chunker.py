def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list:
    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")
    start = 0
    chunks = []
    while start < len(text):
        chunk = text[start:start + chunk_size].strip()
        if chunk:
        
            chunks.append(chunk)
        if start + chunk_size >= len(text):
            break    
        start += chunk_size - overlap
    return chunks