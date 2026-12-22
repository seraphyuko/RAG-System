from psycopg_pool import AsyncConnectionPool
from pgvector.psycopg import register_vector_async
from app.config import settings

async def configure_conn(conn):
    await register_vector_async(conn)

pool = AsyncConnectionPool(
    conninfo=settings.database_url,
    min_size=2,
    max_size=10,
    open=False,
    configure=configure_conn,
)