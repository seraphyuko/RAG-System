from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import documents, query
from app.db.pool import pool

@asynccontextmanager
async def lifespan(app: FastAPI):
    await pool.open()
    yield
    await pool.close()

app = FastAPI(
    title="Enterprise Document Q&A (RAG) API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(documents.router)
app.include_router(query.router)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok"}