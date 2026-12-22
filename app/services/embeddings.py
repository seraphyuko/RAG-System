from google import genai
from google.genai import types
from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)


async def embed_texts(texts: list[str]) -> list[list[float]]:
    response = await client.aio.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(output_dimensionality=1536),
    )
    return [emb.values for emb in response.embeddings]