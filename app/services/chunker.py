from dataclasses import dataclass

@dataclass
class TextChunk:
    chunk_index: int
    page_number: int
    text: str

def chunk_pages(
    pages: list[tuple[int, str]],
    chunk_size: int = 800,
    overlap: int = 120,
) -> list[TextChunk]:
    chunks: list[TextChunk] = []
    chunk_idx = 0

    for page_num, raw_text in pages:
        cleaned = " ".join(raw_text.split())
        if not cleaned:
            continue

        start = 0
        while start < len(cleaned):
            end = start + chunk_size
            piece = cleaned[start:end].strip()
            if piece:
                chunks.append(
                    TextChunk(
                        chunk_index=chunk_idx,
                        page_number=page_num,
                        text=piece,
                    )
                )
                chunk_idx += 1
            start += chunk_size - overlap

    return chunks