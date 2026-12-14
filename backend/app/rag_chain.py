import os
from dotenv import load_dotenv
from google import genai
from .models import Citation

load_dotenv()


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in environment variables.")
    return genai.Client(api_key=api_key)


def generate_grounded_answer(
    question: str, retrieved_chunks: list[dict]
) -> tuple[str, list[Citation]]:
    if not retrieved_chunks:
        return (
            "No indexed documents found matching your request. Please upload a PDF document first.",
            [],
        )

    context_blocks: list[str] = []
    citations: list[Citation] = []

    for idx, chunk in enumerate(retrieved_chunks, start=1):
        source = chunk["source"]
        page = chunk["page"]
        snippet = chunk["text"]
        context_blocks.append(f"[Source {idx}: {source}, Page {page}]\n{snippet}")
        citations.append(
            Citation(
                source=source,
                page=page,
                snippet=snippet[:220] + ("..." if len(snippet) > 220 else ""),
            )
        )

    context_str = "\n\n---\n\n".join(context_blocks)
    prompt = f"""You are a precise enterprise document Q&A assistant.
Answer the user's question using ONLY the provided context excerpts below.
Rules:
1. Do not use outside knowledge or invent details.
2. Cite sources inline using the format (SourceName, Page X).
3. If the answer is not present in the context, reply: "I cannot find this information in the uploaded documents."
4. Keep the response clear, structured, and concise.

Context:
{context_str}

Question: {question}

Answer:"""

    client = _get_client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    answer_text = response.text.strip() if response.text else "No response generated."
    return answer_text, citations