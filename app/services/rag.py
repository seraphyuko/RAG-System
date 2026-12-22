import os
from google import genai
from google.genai import types
from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)

SYSTEM_PROMPT = """You are a precise enterprise document Q&A assistant.
Answer the user's question ONLY using the provided document excerpts.
If the answer cannot be found in the excerpts, say "I don't have enough information in the provided documents to answer that."
Always cite the source filename and page number in brackets like [filename.pdf, p. 1] when referencing facts."""


async def generate_cited_answer(question: str, chunks: list[str] | list[dict]) -> str:
    """Generate a grounded answer from retrieved pgvector chunks using Gemini."""
    formatted_chunks = []
    for i, chunk in enumerate(chunks, start=1):
        if isinstance(chunk, str):
            formatted_chunks.append(chunk)
        else:
            filename = chunk.get("filename", "document")
            page = chunk.get("page_number", chunk.get("page", "?"))
            content = chunk.get("content", chunk.get("text", ""))
            formatted_chunks.append(f"[{filename}, p. {page}]\n{content}")

    context = "\n\n".join(formatted_chunks)

    prompt = f"Context:\n{context}\n\nQuestion: {question}"

    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.0,
        ),
    )
    return response.text

   