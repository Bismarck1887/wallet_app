import asyncio
from sqlalchemy import text

from app.core.db import engine


async def check_connection():
    async with engine.begin() as conn:
        result = await conn.execute(text("SELECT 1"))
        print(result.scalar())


if __name__ == "__main__":
    asyncio.run(check_connection())