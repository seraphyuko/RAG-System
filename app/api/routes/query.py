from fastapi import APIRouter, Depends
from app.api.deps import get_db_conn
from app.models.schemas import Citation, QueryRequest, QueryResponse
from app.services.embeddings import embed_texts
from app.services.rag import generate_cited_answer

from collections.abc import AsyncGenerator
from psycopg import AsyncConnection
from app.db.pool import pool

router = APIRouter(prefix="/query", tags=["Q&A"])

@router.post("", response_model=QueryResponse)
async def query_documents(payload: QueryRequest, conn=Depends(get_db_conn)):
    [query_vec] = await embed_texts([payload.question])

    sql = """
        SELECT
            c.document_id,
            d.filename,
            c.page_number,
            c.chunk_index,
            c.content,
            1 - (c.embedding <=> %s::vector) AS similarity
        FROM document_chunks c
        JOIN documents d ON d.id = c.document_id
        WHERE c.tenant_id = %s
          AND (%s::uuid[] IS NULL OR c.document_id = ANY(%s::uuid[]))
        ORDER BY c.embedding <=> %s::vector
        LIMIT %s
    """
    params = (
        query_vec,
        payload.tenant_id,
        payload.document_ids,
        payload.document_ids,
        query_vec,
        payload.top_k,
    )

    async with conn.cursor() as cur:
        await cur.execute(sql, params)
        records = await cur.fetchall()

    if not records:
        return QueryResponse(
            answer="No relevant context was found in the indexed documents.",
            citations=[],
        )

    citations = [
        Citation(
            document_id=r[0],
            filename=r[1],
            page_number=r[2],
            chunk_index=r[3],
            similarity=round(float(r[5]), 4),
            excerpt=r[4][:220] + ("..." if len(r[4]) > 220 else ""),
        )
        for r in records
    ]

    context_blocks = [
        f"[Source {i + 1} | {r[1]} (p.{r[2] or '?'})]:\n{r[4]}"
        for i, r in enumerate(records)
    ]
    answer = await generate_cited_answer(payload.question, context_blocks)

    return QueryResponse(answer=answer, citations=citations)


async def get_db_conn() -> AsyncGenerator[AsyncConnection, None]:
    async with pool.connection() as conn:
        yield conn