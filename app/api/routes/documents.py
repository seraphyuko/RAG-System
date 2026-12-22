import hashlib
from io import BytesIO
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pypdf import PdfReader
from app.api.deps import get_db_conn
from app.models.schemas import IngestResponse
from app.services.chunker import chunk_pages
from app.services.embeddings import embed_texts

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(
    file: UploadFile = File(...),
    tenant_id: str = Form("default"),
    conn=Depends(get_db_conn),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    raw_bytes = await file.read()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()

    async with conn.transaction():
        async with conn.cursor() as cur:
            await cur.execute(
                "SELECT id FROM documents WHERE tenant_id = %s AND content_sha256 = %s",
                (tenant_id, sha256),
            )
            existing = await cur.fetchone()
            if existing:
                return IngestResponse(
                    document_id=existing[0],
                    filename=file.filename,
                    chunks_indexed=0,
                    deduplicated=True,
                )

            reader = PdfReader(BytesIO(raw_bytes))
            pages = [
                (idx + 1, page.extract_text() or "")
                for idx, page in enumerate(reader.pages)
            ]
            chunks = chunk_pages(pages, chunk_size=800, overlap=120)
            if not chunks:
                raise HTTPException(status_code=422, detail="No extractable text found in PDF.")

            vectors = await embed_texts([c.text for c in chunks])

            await cur.execute(
                """
                INSERT INTO documents (tenant_id, filename, content_sha256)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (tenant_id, file.filename, sha256),
            )
            doc_id = (await cur.fetchone())[0]

            rows = [
                (doc_id, tenant_id, c.chunk_index, c.page_number, c.text, vec)
                for c, vec in zip(chunks, vectors)
            ]
            await cur.executemany(
                """
                INSERT INTO document_chunks
                    (document_id, tenant_id, chunk_index, page_number, content, embedding)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                rows,
            )

    return IngestResponse(
        document_id=doc_id,
        filename=file.filename,
        chunks_indexed=len(chunks),
    )