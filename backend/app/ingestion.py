import fitz  # PyMuPDF


def extract_and_chunk_pdf(
    file_path: str,
    filename: str,
    chunk_size: int = 750,
    overlap: int = 120,
) -> tuple[list[dict], int]:
    """Extracts text page-by-page from a PDF and splits it into overlapping chunks with page metadata."""
    doc = fitz.open(file_path)
    chunks: list[dict] = []

    for page_num in range(len(doc)):
        raw_text = doc[page_num].get_text("text")
        cleaned_text = " ".join(raw_text.split())
        if not cleaned_text:
            continue

        start = 0
        chunk_idx = 0
        while start < len(cleaned_text):
            end = start + chunk_size
            chunk_text = cleaned_text[start:end].strip()
            if chunk_text:
                chunks.append(
                    {
                        "id": f"{filename}_p{page_num + 1}_c{chunk_idx}",
                        "text": chunk_text,
                        "metadata": {
                            "source": filename,
                            "page": page_num + 1,
                        },
                    }
                )
            start += chunk_size - overlap
            chunk_idx += 1

    page_count = len(doc)
    doc.close()
    return chunks, page_count