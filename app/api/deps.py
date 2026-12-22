from collections.abc import AsyncGenerator
from psycopg import AsyncConnection
from app.db.pool import pool

async def get_db_conn() -> AsyncGenerator[AsyncConnection, None]:
    async with pool.connection() as conn:
        yield conn